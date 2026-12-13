let session_id = sessionStorage.getItem("session_id");

if (!session_id) {
    session_id = crypto.randomUUID();
    sessionStorage.setItem("session_id", session_id);
}

const messages_container = document.querySelector('.messages-container');
let messages = JSON.parse(sessionStorage.getItem("messages")) || [];

function saveMessage(role, message) {
    messages.push({ role: role, message: message });
    sessionStorage.setItem("messages", JSON.stringify(messages));
}


const user_input = document.querySelector('.user-input')
const send_btn = document.getElementById('send_button')

const ready_queries=document.getElementsByClassName("ready-query")

const file_input = document.getElementById('file_input');


function scrollToBottom() {
    messages_container.scrollTop = messages_container.scrollHeight;
}


function displayUserMessage(message, save = true) {

    const div = document.createElement("div");
    div.className = "user-message-container";

    const p = document.createElement("p");
    p.innerText = message;

    div.appendChild(p);
    messages_container.appendChild(div);

    if (save) {
        saveMessage("user", message);
    }

    scrollToBottom();
}


function displayAIMessage(message, save = true) {

    console.log("displayAIMessage called with:", message);

    const div = document.createElement("div");
    div.className = "chatbot-message-container";

    const img = document.createElement("img");
    img.src = "./assets/chatbot-icon.png";

    const p = document.createElement("p");
    p.innerText = message;

    div.appendChild(img);
    div.appendChild(p);

    messages_container.appendChild(div);

    console.log("Message container:", div);
    console.log("Messages container:", messages_container);

    if (save) {
        saveMessage("ai", message);
    }

    scrollToBottom();
}


function loadMessages() {

    messages.forEach((item) => {

        if (item.role === "user") {
            displayUserMessage(item.message, false);
        } 
        else if (item.role === "ai") {
            displayAIMessage(item.message, false);
        }

    });

}


async function sendMessage(message, session_id) {

    if (!message.trim()) return;

    displayUserMessage(message);

    try {
        const response = await fetch("http://127.0.0.1:8000/chat/", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                session_id: session_id,
                message: message
            })
        });

        console.log("HTTP Status:", response.status);

        if (!response.ok) {
            throw new Error("Failed to get response from server");
        }

        const data = await response.json();

        console.log("Full API Response:", data);
        console.log("AI Response:", data.response);

        displayAIMessage(data.response);

        console.log("AI message added to DOM");

    } catch (error) {
        console.error("Chat error:", error);
        //displayAIMessage(error.message);
        displayAIMessage("Sorry, something went wrong. Please try again.");
    }
}

function myfun(e) {
    sendMessage(e.currentTarget.innerText, session_id);
}


function myfun2() {
    const message = user_input.value.trim();

    if (!message) return;

    sendMessage(message, session_id);
    user_input.value = "";
}


async function attach_file() {

    const file = file_input.files[0];

    if (!file) return;

    const formData = new FormData();
    formData.append("file", file);

    const response = await fetch("http://127.0.0.1:8000/uploadfile/", {
        method: "POST",
        body: formData
    });

    if (!response.ok) {
        throw new Error("Failed to upload and ingest the file");
    }


    file_input.value = "";
}
 


for(var i=0;i<ready_queries.length;i++)
    ready_queries[i].addEventListener("click",myfun);


send_btn.addEventListener("click",myfun2)

file_input.addEventListener("change", attach_file);
loadMessages();