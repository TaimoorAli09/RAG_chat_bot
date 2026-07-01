document.addEventListener("DOMContentLoaded", () => {
  const API_BASE_URL = "/api";

  // UI DOM Elements Mapping
  const fileInput = document.getElementById("fileInput");
  const sidebarDocsList = document.getElementById("sidebar-docs-list");
  const attachmentPreviewArea = document.getElementById("attachment-preview-area");
  const chatWindow = document.getElementById("chat-window");
  const userInput = document.getElementById("userInput");
  const sendBtn = document.getElementById("sendBtn");
  const themeToggle = document.getElementById("theme-toggle");
  const body = document.body;

  let uploadedDocumentsLibrary = [];

  // Helper to extract dynamic matching file icons
  function getFileIconClass(fileName) {
    const ext = fileName.split(".").pop().toLowerCase();
    if (ext === "pdf") return "fa-regular fa-file-pdf";
    if (ext === "csv") return "fa-regular fa-file-excel";
    if (ext === "docx") return "fa-regular fa-file-word";
    return "fa-regular fa-file-lines";
  }

  /* ================= THEME TOGGLE DRIVER ================= */
  if (themeToggle) {
    themeToggle.addEventListener("click", () => {
      body.classList.toggle("light-theme");
      body.classList.toggle("dark-theme");
      const icon = themeToggle.querySelector("i");
      if (icon) {
        icon.className = body.classList.contains("light-theme") ? "fa-solid fa-moon" : "fa-solid fa-sun";
      }
    });
  }

  /* ================= AUTO RESIZE INPUT ================= */
  if (userInput) {
    userInput.addEventListener("input", function () {
      this.style.height = "auto";
      this.style.height = this.scrollHeight + "px";
    });
  }

  /* ================= MESSAGE APPENDING LOGIC ================= */
  function appendMessage(text, isUser = false) {
    const msgDiv = document.createElement("div");
    msgDiv.className = isUser ? "message user-message" : "message system-message";
    msgDiv.innerHTML = `
            <div class="avatar"><i class="fa-solid ${isUser ? "fa-user" : "fa-robot"}"></i></div>
            <div class="message-text">${text}</div>
        `;
    chatWindow.appendChild(msgDiv);
    chatWindow.scrollTop = chatWindow.scrollHeight;
  }

  async function parseJsonResponse(response) {
    const text = await response.text();
    try { return JSON.parse(text); } catch { return { detail: text }; }
  }

  /* ================= SIDEBAR RENDERING SYSTEM ================= */
  function renderSidebarLibrary() {
    if (!sidebarDocsList) return;
    sidebarDocsList.innerHTML = "";
    if (uploadedDocumentsLibrary.length === 0) {
      sidebarDocsList.innerHTML = '<div class="empty-docs-msg">No documents yet.</div>';
      return;
    }
    uploadedDocumentsLibrary.forEach((fileName) => {
      const div = document.createElement("div");
      div.className = "sidebar-doc-item";
      div.innerHTML = `<i class="${getFileIconClass(fileName)}"></i> ${fileName}`;
      sidebarDocsList.appendChild(div);
    });
  }

  async function loadSavedDocumentsFromBackend() {
    try {
      const res = await fetch(`${API_BASE_URL}/documents`);
      const data = await parseJsonResponse(res);
      uploadedDocumentsLibrary = Array.isArray(data) ? data : [];
      renderSidebarLibrary();
    } catch (err) { console.error("Load documents error:", err); }
  }

  loadSavedDocumentsFromBackend();

  /* ================= FILE UPLOAD PIPELINE ================= */
  if (fileInput) {
    fileInput.addEventListener("change", async () => {
      if (fileInput.files.length === 0) return;

      attachmentPreviewArea.innerHTML = "";
      attachmentPreviewArea.style.display = "flex";

      const formData = new FormData();
      Array.from(fileInput.files).forEach((file) => {
        const pill = document.createElement("div");
        pill.className = "preview-pill";
        pill.innerHTML = `<i class="${getFileIconClass(file.name)}"></i> ${file.name}`;
        attachmentPreviewArea.appendChild(pill);
        formData.append("files", file);

        if (!uploadedDocumentsLibrary.includes(file.name)) {
          uploadedDocumentsLibrary.push(file.name);
        }
      });

      renderSidebarLibrary();
      appendMessage("Uploading document cluster into memory...");

      try {
        const res = await fetch(`${API_BASE_URL}/upload`, { method: "POST", body: formData });
        const data = await parseJsonResponse(res);
        if (res.ok) { appendMessage("Documents parsed and embedded successfully!"); } 
        else { throw new Error(data.detail || "Upload failed"); }
      } catch (err) { appendMessage("Upload failed: " + err.message); }
    });
  }

  /* ================= CHAT ASSISTANCE PIPELINE ================= */
  async function handleSendMessage() {
    const question = userInput.value.trim();
    if (!question) return;

    appendMessage(question, true);
    userInput.value = "";
    userInput.style.height = "auto";

    appendMessage("Thinking...");
    const bubbles = chatWindow.querySelectorAll(".system-message .message-text");
    const thinkingBubble = bubbles[bubbles.length - 1];

    try {
      const res = await fetch(`${API_BASE_URL}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question }),
      });
      const data = await parseJsonResponse(res);

      if (res.ok) {
        let htmlResponse = `<div>${data.answer}</div>`;
        
        if (data.citations && data.citations.length > 0) {
          htmlResponse += `<div class="citations-block" style="margin-top:12px; border-top:1px dashed #444; padding-top:8px; font-size:0.82rem;">`;
          htmlResponse += `<span style="color:#888;"><i class="fa-solid fa-link"></i> Click Source to Open:</span><ul style="margin:5px 0; padding-left:20px; color:#aaa;">`;

          data.citations.forEach((cite) => {
            // 🚨 SIMPLE LAYER ASSIGNMENT:
            // Backend se direct variables mil rahe hain, is liye url simple ban gaya hai
            // target="_blank" use karne se file new browser tab mein khulegi bina chat window disturb kiye
            let fileUrl = `${API_BASE_URL}/documents/${encodeURIComponent(cite.file_name)}#page=${cite.page_number}`;

            htmlResponse += `<li style="margin-bottom:5px;">
                <a href="${fileUrl}" target="_blank" 
                   style="color: #64b5f6; text-decoration: none; font-weight: 500; cursor: pointer;">
                    <i class="fa-solid fa-file-lines"></i> ${cite.source_label}
                </a>
                <span style="color:#4caf50; margin-left:8px; background:rgba(76,175,80,0.1); padding:1px 5px; border-radius:3px; font-size: 0.75rem;">
                    <i class="fa-solid fa-bullseye"></i> ${cite.match_percentage}% match
                </span>
            </li>`;
          });
          htmlResponse += `</ul></div>`;
        }
        thinkingBubble.innerHTML = htmlResponse;
      } else { throw new Error(data.detail || "Chat routing exception"); }
    } catch (err) { thinkingBubble.innerText = "Error: " + err.message; }
  }

  if (sendBtn) sendBtn.addEventListener("click", handleSendMessage);
  if (userInput) {
    userInput.addEventListener("keydown", (e) => {
      if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); handleSendMessage(); }
    });
  }
});