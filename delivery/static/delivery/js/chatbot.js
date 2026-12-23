// Get HTML elements

const chatbotToggle = document.getElementById("chatbot-toggle");

const chatbotContainer = document.getElementById("chatbot-container");

const closeChatbot = document.getElementById("close-chatbot");

const chatbotForm = document.getElementById("chatbot-form");

const chatbotInput = document.getElementById("chatbot-input");

const chatbotMessages = document.getElementById("chatbot-messages");

const sendButton = document.getElementById("send-button");

// Open and close chatbot

chatbotToggle.addEventListener("click", function () {
  chatbotContainer.classList.toggle("show");

  if (chatbotContainer.classList.contains("show")) {
    chatbotToggle.textContent = "✕";

    chatbotInput.focus();
  } else {
    chatbotToggle.textContent = "💬";
  }
});

// Close chatbot

closeChatbot.addEventListener("click", function () {
  chatbotContainer.classList.remove("show");

  chatbotToggle.textContent = "💬";
});

// Display messages

function addMessage(message, type) {
  const messageDiv = document.createElement("div");

  messageDiv.classList.add("chat-message");

  messageDiv.classList.add(type);

  messageDiv.textContent = message;

  chatbotMessages.appendChild(messageDiv);

  chatbotMessages.scrollTop = chatbotMessages.scrollHeight;

  return messageDiv;
}

// Suggested questions

const suggestions = document.querySelectorAll(".suggestion-btn");

suggestions.forEach(function (button) {
  button.addEventListener("click", function () {
    chatbotInput.value = button.textContent.trim();

    chatbotInput.focus();
  });
});

// Send question to Django

chatbotForm.addEventListener("submit", async function (event) {
  event.preventDefault();

  const question = chatbotInput.value.trim();

  if (question === "" || sendButton.disabled) {
    return;
  }

  // Display user's message

  addMessage(question, "user-message");

  // Collect form data

  const formData = new FormData(chatbotForm);

  // Clear input field

  chatbotInput.value = "";

  // Disable send button

  sendButton.disabled = true;

  // Display typing indicator

  const typingMessage = addMessage("JobNexa AI is thinking...", "bot-message");

  typingMessage.classList.add("typing-message");

  try {
    // Send POST request to Django

    const response = await fetch(chatbotForm.action, {
      method: "POST",

      body: formData,
    });

    // Convert JSON response into JavaScript object

    const data = await response.json();

    // Remove typing indicator

    typingMessage.remove();

    // Display chatbot response

    if (data.answer) {
      addMessage(data.answer, "bot-message");
    } else {
      addMessage("Unable to generate a response.", "bot-message");
    }
  } catch (error) {
    typingMessage.remove();

    addMessage(
      "Unable to connect to the AI Assistant. Please try again.",
      "bot-message",
    );
  } finally {
    sendButton.disabled = false;

    chatbotInput.focus();
  }
});
