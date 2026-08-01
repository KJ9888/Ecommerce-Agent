async function sendMessage() {
    const input = document.getElementById("user-input");
    const chat = document.getElementById("chat-box");
    const message = input.value.trim();
    if (message === "") return;

    // User message
    chat.innerHTML += `
        <div class="message user">
            <div class="bubble">${message}</div>
        </div>
    `;
    input.value = "";
    chat.scrollTop = chat.scrollHeight;

    // Typing indicator
    const typingId = `typing-${Date.now()}`;
    chat.innerHTML += `
        <div class="message bot" id="${typingId}">
            <div class="bubble">Thinking about the best options for you…</div>
        </div>
    `;
    chat.scrollTop = chat.scrollHeight;

    try {
        const response = await fetch("/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ query: message })
        });

        const data = await response.json();

        // remove typing indicator
        const typingNode = document.getElementById(typingId);
        if (typingNode) typingNode.remove();

        chat.innerHTML += `
            <div class="message bot">
                <div class="bubble">${data.answer}</div>
            </div>
        `;
        chat.scrollTop = chat.scrollHeight;
    } catch (err) {
        const typingNode = document.getElementById(typingId);
        if (typingNode) typingNode.remove();

        chat.innerHTML += `
            <div class="message bot">
                <div class="bubble">
                    Sorry, something went wrong while fetching product details. Please try again.
                </div>
            </div>
        `;
        chat.scrollTop = chat.scrollHeight;
    }
}

document
    .getElementById("user-input")
    .addEventListener("keypress", function (e) {
        if (e.key === "Enter") {
            sendMessage();
        }
    });