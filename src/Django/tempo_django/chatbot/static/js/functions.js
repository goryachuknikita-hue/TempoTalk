
var questions_asked = 0;
var inputField = document.getElementById('userInput');

inputField.addEventListener("input", function(){
    var textBox = inputField.value;
    if (textBox !== ""){
        if(document.querySelector("#typingUsr")){

            return;
        }
        else {
            showUserTyping();
        }
    }
    else {
        hideUserTyping();
    }
});

inputField.addEventListener("keypress", function(event) {
    if (event.key === 'Enter'){
        event.preventDefault();
        document.getElementById('sendButton').click();
        hideUserTyping();
    }
});


function sendMessage() {
    var userInput = document.getElementById('userInput').value;
    var sendButton = document.getElementById('sendButton');
    var inputField = document.getElementById('userInput');
    inputField.value = "";
    
    // creating div and paragraph elements to contain the user response

    var userResponse = document.createElement("div");
    userResponse.setAttribute("id", "usr-msg")

    var userPara = document.createElement("p");
    userPara.setAttribute("id", "userRes");
    var UserTextNode = document.createTextNode(userInput);
    userPara.appendChild(UserTextNode);
   
    userResponse.appendChild(userPara)

    inputField.disabled = true;
    sendButton.disabled = true;
    
    document.getElementById('response').appendChild(userResponse);;
    
    showBotTyping();

    $.get('/analyze_emotion/', { text: userInput}, function(emotionData) {
        var emotion = emotionData.emotion;
        console.log(emotion);

        $.post('/chat/', { message: userInput }, function(data) {
            questions_asked++;
            var botResponse = document.createElement("div");
            botResponse.setAttribute("id", "bot-msg");

            var botPara = document.createElement("p");
            botPara.setAttribute("id", "botRes");
            if(data.length === 0){
                var botTextNode = document.createTextNode("I'm sorry, I didn't understand that. Could we reload the page and start again?");
                inputField.disabled = true;
                sendButton.disabled = true;
            }
            else{var botTextNode = document.createTextNode(data[0].text);}
            botPara.appendChild(botTextNode);
            botResponse.appendChild(botPara)

            console.log(data)
            if (questions_asked === 4) {

                RecommendSongs();
                questions_asked = 0;
                
            }
            

            document.getElementById('response').appendChild(botResponse);
            if(data.length === 0){
                inputField.disabled = true;
                sendButton.disabled = true;
            }
            else{
                inputField.disabled = false;
                sendButton.disabled = false;
            }

            autoScroll();

            hideBotTyping();

        }).fail(function(_xhr, _textStatus, _errorThrown) {
            var botResponse = document.createElement("div");
            botResponse.setAttribute("id", "bot-msg");

            var botPara = document.createElement("p");
            botPara.setAttribute("id", "botRes");
            var botTextNode = document.createTextNode("Failed to get a response");
            botPara.appendChild(botTextNode);
            botResponse.appendChild(botPara);

            document.getElementById('response').appendChild(botResponse);
            inputField.disabled = false;
            sendButton.disabled = false;

            autoScroll();

            hideBotTyping();
            
            
        });
    
    }).fail(function(_xhr, _textStatus, _errorThrown) {
        var botResponse = document.createElement("p");
        botResponse.setAttribute("id", "botRes");
        var botTextNode = document.createTextNode("Emotion analysis failed, please try again.");
        botResponse.appendChild(botTextNode);

        // Handle the error if emotion analysis fails
        document.getElementById('response').appendChild(botResponse);
        inputField.disabled = false;
        sendButton.disabled = false;

        autoScroll();

        hideBotTyping();
    });

    autoScroll();
    
}


function FinalResults(links){
    const filtered = [];


    Object.entries(links).forEach(link => {
        const [name, obj] = link;

        var botResponse = document.createElement("div");
        botResponse.setAttribute("id", "bot-msg");
        var botPara = document.createElement("p");
        botPara.setAttribute("id", "SongRes");
        
        console.log(name);
        Object.entries(obj).reverse().forEach(entry =>{
            const [objkey, value] = entry;
                
                if (objkey === "song_url"){filtered.push(value)
                    var naa = document.createTextNode(name);
                    var nodeLink = document.createElement("a");
                    nodeLink.textContent = "click here to listen";
                    nodeLink.setAttribute("href", value);
                    nodeLink.setAttribute("target", "_blank");
                    botPara.appendChild(naa);
                    botPara.appendChild(document.createElement("br"));
                    botPara.appendChild(nodeLink);
                };
                
                if (objkey === "image_url"){
                    var picture = document.createElement("img");
                    picture.src = value;
                    picture.setAttribute("id", "song_pic")
                    botResponse.appendChild(picture);
                };
                

            });

            botResponse.appendChild(botPara);

            document.getElementById('response').appendChild(botResponse);

            autoScroll();
        

    });
}

function FinishButtons(){
    var botResponse = document.createElement("div");
    botResponse.setAttribute("id", "bot-msg");
    var Reloader = document.createElement("button");
    Reloader.setAttribute("id", "ReloadButton");
    Reloader.setAttribute("onclick", "window.location.reload()");
    Reloader.textContent = "Want to try again?";
    var MoreSong = document.createElement("button");
    MoreSong.setAttribute("id", "MoreButton");
    MoreSong.setAttribute("onclick", "RecommendSongs()");
    MoreSong.textContent = "Want some more songs?";

    botResponse.appendChild(Reloader);
    botResponse.appendChild(MoreSong);

    document.getElementById('response').appendChild(botResponse);
    
    inputField.disabled = true;
    sendButton.disabled = true;
    
    autoScroll();

}

function RecommendSongs(){
    $.get('/get_database_songs/', function(Recommendations) {
        console.log('Song Recommendations:', Recommendations);
        
        $.ajax({
            url: '/get_spotify_link/',
            type: 'POST',
            contentType: 'application/json',
            data: JSON.stringify({ songs: Recommendations}),
            dataType: 'json',
            success: function(links) {

                var botResponse = document.createElement("div");
                botResponse.setAttribute("id", "bot-msg");

                var botPara = document.createElement("p");
                botPara.setAttribute("id", "botRes");
                
                console.log('Trigger view called successfully.');
                console.log('Song Links:', links);
                console.log(typeof links);

                FinalResults(links);
                FinishButtons();                               
                
            },
            error: function() {
                console.log('Error calling the trigger view.');
            }
        });

    }).fail(function() {
        console.log('Error calling the trigger view.');
    });

}

function autoScroll(){
    var chatDisplay = $('#response');
    chatDisplay.scrollTop(chatDisplay.prop("scrollHeight"));
}

function showBotTyping(){
    var typeBubble = document.createElement("span");
    typeBubble.setAttribute("id", "typingBot")
    document.getElementById('response').appendChild(typeBubble);
}

function hideBotTyping(){
    var typeBubble = document.querySelector("#typingBot");
    if (typeBubble) {
        typeBubble.remove();
    }
}

function showUserTyping(){
    var userResponse = document.createElement("div");
    userResponse.setAttribute("id", "usr-type")
    var typeBubble = document.createElement("span");
    typeBubble.setAttribute("id", "typingUsr")
    userResponse.appendChild(typeBubble);
    document.getElementById('response').appendChild(userResponse);
}

function hideUserTyping(){
    var typeBubble = document.querySelector("#usr-type");
    if (typeBubble) {
        typeBubble.remove();
    }
}

function togglePopup(){
    
    if(document.getElementById("popup").style.display === "block"){
        document.getElementById("popup").style.display = "none";
    }
    else{
        document.getElementById("popup").style.display = "block";
    }

}

// This function is to trigger the dialogue of the chatbot when the webpage is loaded
function triggerRule(intentName) {
    $.post('/trigger_rasa_rule/', { intent: intentName }, function(data) {
        var botResponse = document.createElement("p");
        botResponse.setAttribute("id", "botRes");
        var botTextNode = document.createTextNode(data[0].text);
        botResponse.appendChild(botTextNode);

        document.getElementById('response').appendChild(botResponse);
    }).fail(function() {
        var botResponse = document.createElement("p");
        botResponse.setAttribute("id", "botRes");
        var botTextNode = document.createTextNode("Failed to get a response.");
        botResponse.appendChild(botTextNode);
        

        document.getElementById('response').appendChild(botResponse);
    });
}

$(window).on('load', function() {
     triggerRule('open');
    });