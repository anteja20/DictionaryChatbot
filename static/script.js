function escapeHtml(text) {
    return text
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
}

function formatBotResponse(text) {
    return escapeHtml(text).replace(
        /(https:\/\/www\.google\.com\/search\?q=\S+)/g,
        '<a href="$1" target="_blank" rel="noopener noreferrer">$1</a>'
    );
}

function getModelBadge(model, complexity) {
    const badgeMap = {
        "gemini-2.5-flash": { icon: "⚡", label: "Fast Model", color: "#4CAF50" },
        "gemini-1.5-flash": { icon: "🧠", label: "Smart Model", color: "#2196F3" },
        "dictionary-tool": { icon: "📖", label: "Dictionary", color: "#FF9800" },
        "wikipedia-tool": { icon: "🌐", label: "Wikipedia", color: "#9C27B0" }
    };
    
    const badge = badgeMap[model] || { icon: "🤖", label: model, color: "#666" };
    const complexityText = complexity ? ` • ${complexity.toUpperCase()}` : "";
    
    return `<span style="display: inline-block; background: ${badge.color}; color: white; padding: 2px 8px; border-radius: 12px; font-size: 0.85em; margin-left: 8px;">${badge.icon} ${badge.label}${complexityText}</span>`;
}

function appendMessage(text, sender, model = null, complexity = null) {
    const chat = document.getElementById("chat-box");
    const wrapper = document.createElement("div");
    wrapper.className = `message ${sender}`;

    const bubble = document.createElement("div");
    bubble.className = "message-bubble";
    if (sender === "bot") {
        const modelBadge = model ? getModelBadge(model, complexity) : "";
        bubble.innerHTML = `<strong>Assistant${modelBadge}</strong><br>${formatBotResponse(text)}`;
    } else {
        bubble.innerHTML = `<strong>You</strong><br>${escapeHtml(text)}`;
    }

    wrapper.appendChild(bubble);
    chat.appendChild(wrapper);
    chat.scrollTop = chat.scrollHeight;
}

function getModelLabel(model, complexity) {
    const badgeMap = {
        "gemini-2.5-flash": { icon: "⚡", label: "Gemini 2.5 Flash" },
        "gemini-1.5-flash": { icon: "🧠", label: "Gemini 1.5 Flash" },
        "dictionary-tool": { icon: "📖", label: "Dictionary Tool" },
        "wikipedia-tool": { icon: "🌐", label: "Wikipedia Tool" },
        "mixed-tools": { icon: "🧩", label: "Wiki + Dictionary" }
    };

    const badge = badgeMap[model] || { icon: "🤖", label: model };
    return `${badge.icon} ${badge.label}${complexity ? ` • ${complexity.toUpperCase()}` : ""}`;
}

function updateModelStatus(model, complexity) {
    const status = document.getElementById("model-display");
    if (!status) return;

    status.innerHTML = `Last model used: <strong>${getModelLabel(model, complexity)}</strong>`;
}

function showTypingIndicator() {
    const chat = document.getElementById("chat-box");
    const typing = document.createElement("div");
    typing.className = "message bot";
    typing.id = "typing";
    typing.innerHTML = `
        <div class="message-bubble typing-bubble">
            <span></span><span></span><span></span>
        </div>
    `;
    chat.appendChild(typing);
    chat.scrollTop = chat.scrollHeight;
}

function sendMessage() {
    const input = document.getElementById("message");
    const message = input.value.trim();
    const modelChoice = document.getElementById("model-choice").value;

    if (message === "") {
        return;
    }

    appendMessage(message, "user");
    input.value = "";
    showTypingIndicator();

    fetch("/chat", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ message, modelMode: modelChoice })
    })
    .then(async response => {
        const data = await response.json().catch(() => null);
        const typing = document.getElementById("typing");
        if (typing) {
            typing.remove();
        }

        if (!response.ok || !data) {
            const errorText = (data && (data.error || data.response)) || "Server connection failed.";
            appendMessage(`Error: ${errorText}`, "bot");
            updateModelStatus("unknown", null);
            return;
        }

        const responseText = data.response || data.error || "Sorry, I could not generate a response.";
        const model = data.model || "unknown";
        const complexity = data.complexity || null;
        
        appendMessage(responseText, "bot", model, complexity);
        updateModelStatus(model, complexity);
    })
    .catch(error => {
        const typing = document.getElementById("typing");
        if (typing) {
            typing.remove();
        }

        appendMessage(`Error connecting to the server: ${error.message || error}`, "bot");
        updateModelStatus("unknown", null);
    });
}

const input = document.getElementById("message");
input.addEventListener("keypress", function(event) {
    if (event.key === "Enter") {
        event.preventDefault();
        sendMessage();
    }
});
