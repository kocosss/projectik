export const ui = {
  chatWindow: document.getElementById("chatWindow"),
  chatForm: document.getElementById("chatForm"),
  messageInput: document.getElementById("messageInput"),
  sendBtn: document.getElementById("sendBtn"),
  clearBtn: document.getElementById("clearBtn"),
  logoutBtn: document.getElementById("logoutBtn"),
  userLabel: document.getElementById("userLabel"),
  typingIndicator: document.getElementById("typingIndicator"),
  errorBox: document.getElementById("errorBox"),

  authModal: document.getElementById("authModal"),
  modalTitle: document.getElementById("modalTitle"),
  authForm: document.getElementById("authForm"),
  usernameInput: document.getElementById("usernameInput"),
  passwordInput: document.getElementById("passwordInput"),
  authError: document.getElementById("authError"),
  switchModeBtn: document.getElementById("switchModeBtn"),

  addMessage(sender, text) {
    const div = document.createElement("div");
    div.className = `message ${sender}`;
    div.textContent = text;
    this.chatWindow.appendChild(div);
    this.chatWindow.scrollTop = this.chatWindow.scrollHeight;
  },

  clearMessages() {
    this.chatWindow.innerHTML = "";
  },

  setTyping(isTyping) {
    this.typingIndicator.classList.toggle("hidden", !isTyping);
    this.messageInput.disabled = isTyping;
    this.sendBtn.disabled = isTyping;
    if (!isTyping) this.messageInput.focus();
  },

  showError(text) {
    this.errorBox.textContent = text;
    this.errorBox.classList.remove("hidden");
    setTimeout(() => this.errorBox.classList.add("hidden"), 4000);
  },
};
