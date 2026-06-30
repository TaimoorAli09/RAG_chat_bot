document.addEventListener("DOMContentLoaded", () => {

    // 🚨 PERFECT UNIFORM PATH SELECTION (No trailing slash mixup)
    const API_BASE_URL = "/api";

    // DOM Elements Mapping
    const fileInput = document.getElementById('fileInput');
    const sidebarDocsList = document.getElementById('sidebar-docs-list');
    const attachmentPreviewArea = document.getElementById('attachment-preview-area');
    const chatWindow = document.getElementById('chat-window');
    const userInput = document.getElementById('userInput');
    const sendBtn = document.getElementById('sendBtn');
    const themeToggle = document.getElementById('theme-toggle');
    const body = document.body;

    let uploadedDocumentsLibrary = [];

    /* ================= THEME DRIVER ================= */
    if (themeToggle) {
        themeToggle.addEventListener('click', () => {
            body.classList.toggle('light-theme');
            body.classList.toggle('dark-theme');

            const icon = themeToggle.querySelector('i');
            if (icon) {
                icon.className = body.classList.contains('light-theme')
                    ? 'fa-solid fa-moon'
                    : 'fa-solid fa-sun';
            }
        });
    }

    /* ================= AUTO RESIZE INPUT ================= */
    if (userInput) {
        userInput.addEventListener('input', function () {
            this.style.height = 'auto';
            this.style.height = this.scrollHeight + 'px';
        });
    }

    /* ================= MESSAGE APPENDING LOGIC ================= */
    function appendMessage(text, isUser = false) {
        const msgDiv = document.createElement('div');
        msgDiv.className = isUser ? 'message user-message' : 'message system-message';

        msgDiv.innerHTML = `
            <div class="avatar">
                <i class="fa-solid ${isUser ? 'fa-user' : 'fa-robot'}"></i>
            </div>
            <div class="message-text">${text}</div>
        `;

        chatWindow.appendChild(msgDiv);
        chatWindow.scrollTop = chatWindow.scrollHeight;
    }

    /* ================= JSON DATA PARSER ================= */
    async function parseJsonResponse(response) {
        const text = await response.text();
        try {
            return JSON.parse(text);
        } catch {
            return { detail: text || `Request failed with status ${response.status}` };
        }
    }

    /* ================= SIDEBAR RENDERING SYSTEM ================= */
    function renderSidebarLibrary() {
        if (!sidebarDocsList) return;
        sidebarDocsList.innerHTML = '';

        if (uploadedDocumentsLibrary.length === 0) {
            sidebarDocsList.innerHTML = '<div class="empty-docs-msg">No documents yet.</div>';
            return;
        }

        uploadedDocumentsLibrary.forEach(fileName => {
            const div = document.createElement('div');
            div.className = 'sidebar-doc-item';
            div.innerHTML = `<i class="fa-regular fa-file-pdf"></i> ${fileName}`;
            sidebarDocsList.appendChild(div);
        });
    }

    /* ================= INITIAL LOAD FOR SAVED DOCUMENTS ================= */
    async function loadSavedDocumentsFromBackend() {
        try {
            const res = await fetch(`${API_BASE_URL}/documents`);
            const data = await parseJsonResponse(res);

            uploadedDocumentsLibrary = Array.isArray(data) ? data : [];
            renderSidebarLibrary();
        } catch (err) {
            console.error("Document load error:", err);
        }
    }

    // Call document library listing initial bootstrap
    loadSavedDocumentsFromBackend();

    /* ================= FILE UPLOAD CORE PIPELINE ================= */
    if (fileInput) {
        fileInput.addEventListener('change', async () => {
            if (fileInput.files.length === 0) return;

            attachmentPreviewArea.innerHTML = '';
            attachmentPreviewArea.style.display = 'flex';

            Array.from(fileInput.files).forEach(file => {
                const pill = document.createElement('div');
                pill.className = 'preview-pill';
                pill.innerHTML = `<i class="fa-solid fa-file-pdf"></i> ${file.name}`;
                attachmentPreviewArea.appendChild(pill);

                if (!uploadedDocumentsLibrary.includes(file.name)) {
                    uploadedDocumentsLibrary.push(file.name);
                }
            });

            renderSidebarLibrary();
            appendMessage("Uploading documents...");

            const formData = new FormData();
            for (let file of fileInput.files) {
                formData.append("files", file);
            }

            try {
                // 🚨 FIXED: Strict unified routing endpoints pass mapped
                const res = await fetch(`${API_BASE_URL}/upload`, {
                    method: "POST",
                    body: formData
                });

                const data = await parseJsonResponse(res);

                if (res.ok) {
                    appendMessage("Documents processed successfully!");
                } else {
                    throw new Error(data.detail || "Upload failed");
                }
            } catch (err) {
                appendMessage("Upload failed: " + err.message);
            }
        });
    }

    /* ================= CONTEXT CHAT ASSISTANCE PIPELINE ================= */
    async function handleSendMessage() {
        const question = userInput.value.trim();
        if (!question) return;

        appendMessage(question, true);

        userInput.value = '';
        userInput.style.height = 'auto';

        appendMessage("Thinking...");

        const bubbles = chatWindow.querySelectorAll('.system-message .message-text');
        const thinkingBubble = bubbles[bubbles.length - 1];

        try {
            // 🚨 FIXED: Strict unified routing endpoints pass mapped
            const res = await fetch(`${API_BASE_URL}/chat`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ question })
            });

            const data = await parseJsonResponse(res);

            if (res.ok) {
                thinkingBubble.innerText = data.answer;
            } else {
                throw new Error(data.detail || "Chat error");
            }
        } catch (err) {
            thinkingBubble.innerText = "Error: " + err.message;
        }
    }

    if (sendBtn) sendBtn.addEventListener('click', handleSendMessage);

    if (userInput) {
        userInput.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                handleSendMessage();
            }
        });
    }

});