function sendMessage(){

let input=document.getElementById("message");

let message=input.value;

let chat=document.getElementById("chat-box");

chat.innerHTML+=`<div class="user">${message}</div>`;

fetch("/chat",{

method:"POST",

headers:{

"Content-Type":"application/json"

},

body:JSON.stringify({

message:message

})

})

.then(response=>response.json())

.then(data=>{

chat.innerHTML+=`<div class="bot">${data.response}</div>`;

chat.scrollTop=chat.scrollHeight;

});

input.value="";

}