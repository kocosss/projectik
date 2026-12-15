import { api, storage } from "./api.js";
import { ui } from "./ui.js";

let isRegisterMode = false;

async function startSession(forceNew = false) {
  ui.clearMessages();
  try {
    let sessionId = storage.getSessionId();
    if (!sessionId || forceNew) {
      const session = await api.createSession();
      sessionId = session.id;
      storage.saveSession(sessionId);
    }

    const messages = await api.getHistory(sessionId);
    messages.forEach((m) => ui.addMessage(m.sender, m.text));
  } catch (err) {
    storage.clear();
    ui.authModal.classList.remove("hidden");
  }
}

// Отправка сообщения
ui.chatForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const text = ui.messageInput.value.trim();
  if (!text) {
    ui.showError("Введите текст сообщения");
    return;
  }

  ui.messageInput.value = "";
  ui.addMessage("user", text);
  ui.setTyping(true);

  try {
    const sessionId = storage.getSessionId();
    const [response] = await Promise.all([
      api.sendMessage(sessionId, text),
      new Promise((r) => setTimeout(r, 700)), // небольшая задержка для индикатора печати
    ]);
    ui.addMessage("bot", response.bot_message.text);
  } catch (err) {
    ui.showError(err.message);
  } finally {
    ui.setTyping(false);
  }
});

// Очистка чата (создание новой сессии)
ui.clearBtn.addEventListener("click", () => startSession(true));

// Переключение Вход / Регистрация
ui.switchModeBtn.addEventListener("click", () => {
  isRegisterMode = !isRegisterMode;
  ui.modalTitle.textContent = isRegisterMode ? "Регистрация" : "Вход в чат";
  ui.switchModeBtn.textContent = isRegisterMode
    ? "Уже есть аккаунт? Войти"
    : "Нет аккаунта? Зарегистрироваться";
  ui.authError.classList.add("hidden");
});

// Авторизация
ui.authForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const username = ui.usernameInput.value.trim();
  const password = ui.passwordInput.value.trim();

  if (username.length < 3 || password.length < 4) {
    ui.authError.textContent = "Логин от 3 символов, пароль от 4 символов";
    ui.authError.classList.remove("hidden");
    return;
  }

  try {
    if (isRegisterMode) {
      await api.register(username, password);
    }
    const data = await api.login(username, password);
    storage.saveAuth(data.access_token, data.username);

    ui.userLabel.textContent = data.username;
    ui.authModal.classList.add("hidden");
    await startSession(true);
  } catch (err) {
    ui.authError.textContent = err.message;
    ui.authError.classList.remove("hidden");
  }
});

// Выход
ui.logoutBtn.addEventListener("click", () => {
  storage.clear();
  ui.clearMessages();
  ui.authModal.classList.remove("hidden");
});

// При загрузке страницы
if (storage.getToken()) {
  ui.userLabel.textContent = storage.getUsername();
  ui.authModal.classList.add("hidden");
  startSession(false);
}
