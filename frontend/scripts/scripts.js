window.addEventListener("beforeunload", function () {
    console.log("PAGE IS RELOADING!");
});


//setting session id
let session_id = sessionStorage.getItem("session_id");

if (!session_id) {
    session_id = crypto.randomUUID();
    sessionStorage.setItem("session_id", session_id);
}


//getting variables
const input = document.querySelector(".user-input");
const messages = document.querySelector(".messages-container");
const suggestions_queries = document.querySelectorAll(".ready-query");
const attaching_files = document.getElementById("file_input");
const send_button = document.getElementById("send_button");

//functions


async function attach_file(){
    const file = attaching_files.files[0];

    if (!file) 
        return;

    const formData = new FormData();
    formData.append("file", file);
    let response=await fetch("http://127.0.0.1:8000/uploadfile/",{
        method: "POST",
        body: formData
    });
    if (response.ok) 
    {
        const data = await response.json();

        const success_message = document.createElement("div");
        success_message.className = "file-success-message";

        const icon = document.createElement("span");
        icon.className = "material-symbols-rounded";
        icon.innerText = "check_circle";

        const message = document.createElement("span");
        message.innerText = data.filename + " uploaded successfully!";

        success_message.appendChild(icon);
        success_message.appendChild(message);

        document.querySelector(".messages-container").appendChild(success_message);

        attaching_files.value = "";
    } 
    else {
        throw new Error("Failed to upload and ingest the file");
    }
    
}
function displayMessage(role, text) {

    const new_div = document.createElement("div");

    if (role === "user") {
        new_div.className = "user-message-container";

        const p = document.createElement("p");
        p.textContent = text;
        new_div.appendChild(p);
    }
    else {
        new_div.className = "chatbot-message-container";

        const new_img = document.createElement("img");
        new_img.src = "./assets/chatbot-icon.png";

        const response_content = document.createElement("div");
        response_content.className = "chatbot-response";

        response_content.innerHTML = marked.parse(text);

        new_div.appendChild(new_img);
        new_div.appendChild(response_content);
    }

    messages.appendChild(new_div);
    messages.scrollTop = messages.scrollHeight;
}


// function displayMessage(role, text) {

//     const new_div = document.createElement("div");
//     const p = document.createElement("p");

//     p.innerHTML = marked.parse(text);
//     //p.textContent = text;
//     new_div.appendChild(p);

//     if (role == "user") {
//         new_div.className = "user-message-container";
//     }
//     else {
//         new_div.className = "chatbot-message-container";

//         const new_img = document.createElement("img");
//         new_img.src = "./assets/chatbot-icon.png";

//         new_div.prepend(new_img);
//     }

//     messages.appendChild(new_div);

//     messages.scrollTop = messages.scrollHeight;
// }


async function sendMessage(text){

    displayMessage("user",text);
    try
    {
        let response = await fetch("http://127.0.0.1:8000/chat/",{
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                session_id:session_id,
                message:text
            })

        })

        if (!response.ok) {
            throw new Error("Failed to get response from server");
        }

        const data=await response.json();
        console.log(data.response)
        displayMessage("assistant",data.response)
    }
    catch (error) {
        console.error(error);
        displayMessage("assistant","Sorry, something went wrong. Please try again.");
    }
}

function myfunc1(e) {
    e.preventDefault();

    const clicked_element = e.currentTarget;

    if (clicked_element.classList.contains("ready-query")) {
        sendMessage(clicked_element.innerText);
    }
    else {
        const text = input.value.trim();

        if (text === "")
            return;

        sendMessage(text);
        input.value = "";
    }
}


//adding events

attaching_files.addEventListener('change',attach_file);

for(var i=0;i<suggestions_queries.length;i++)
{
    suggestions_queries[i].addEventListener('click',myfunc1);
}

send_button.addEventListener('click',myfunc1);

const attach_button = document.getElementById("attach_file_button");
attach_button.addEventListener("click", () => {
    attaching_files.click();
});