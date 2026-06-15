"""
SMART HOSPITAL ENQUIRY CHATBOT USING PYTHON
Type of Agent: Simple Reflex Agent
Algorithm: Rule-Based Keyword Matching

When you run this file, it automatically opens the chatbot
in your default web browser.
"""

import webbrowser
import threading
import http.server
import socketserver
import os

PORT = 8000

# ------------------------------------------------------
# Knowledge Base (predefined questions & answers)
# ------------------------------------------------------
hospital_data = {
    "doctor": "Doctors are available from 9:00 AM to 6:00 PM.",
    "appointment": "Appointments can be booked between 8:00 AM and 5:00 PM.",
    "ambulance": "Emergency ambulance service is available 24/7.",
    "blood bank": "Blood bank facility is available on the 1st floor.",
    "pharmacy": "Hospital pharmacy remains open 24 hours.",
    "emergency": "Emergency ward operates all day and night.",
    "location": "The hospital is located in Bengaluru, Karnataka.",
    "departments": "Available departments: Cardiology, Neurology, Orthopedics, Pediatrics, and General Medicine.",
    "visiting hours": "Patient visiting hours are from 4:00 PM to 7:00 PM.",
    "contact": "Hospital contact number: +91-9876543210.",
    "icu": "ICU facility is available with advanced monitoring systems.",
    "insurance": "Cashless insurance services are available for selected providers."
}

# ------------------------------------------------------
# HTML Page (Frontend - generated from the same data above)
# ------------------------------------------------------
def generate_html():
    services_list = "".join(
        f"<button onclick=\"quickSend('{k}')\">{k.title()}</button>"
        for k in hospital_data
    )

    # Convert Python dict to JS object string
    js_data = "{\n" + ",\n".join(
        f'    "{k}": "{v}"' for k, v in hospital_data.items()
    ) + "\n}"

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Smart Hospital Enquiry Chatbot</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: 'Segoe UI', Arial, sans-serif; }}
  body {{
    background: linear-gradient(135deg, #e0f7fa, #e1f5fe);
    display: flex;
    justify-content: center;
    align-items: center;
    min-height: 100vh;
    padding: 20px;
  }}
  .chat-container {{
    width: 100%;
    max-width: 600px;
    background: #ffffff;
    border-radius: 16px;
    box-shadow: 0 8px 24px rgba(0,0,0,0.12);
    overflow: hidden;
    display: flex;
    flex-direction: column;
    height: 85vh;
  }}
  .chat-header {{
    background: #00838f;
    color: white;
    padding: 18px 20px;
    text-align: center;
  }}
  .chat-header h1 {{ font-size: 18px; letter-spacing: 1px; }}
  .chat-header p {{ font-size: 12px; opacity: 0.85; margin-top: 4px; }}
  .chat-body {{
    flex: 1;
    padding: 16px;
    overflow-y: auto;
    background: #f7fbfc;
    display: flex;
    flex-direction: column;
  }}
  .message {{
    max-width: 80%;
    padding: 10px 14px;
    border-radius: 12px;
    margin-bottom: 10px;
    font-size: 14px;
    line-height: 1.4;
    white-space: pre-wrap;
  }}
  .bot {{ background: #e0f2f1; color: #004d40; border-bottom-left-radius: 2px; align-self: flex-start; }}
  .user {{ background: #00838f; color: white; margin-left: auto; border-bottom-right-radius: 2px; }}
  .quick-buttons {{
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    padding: 10px 16px;
    background: #f0f8f9;
    border-top: 1px solid #d9e6e8;
  }}
  .quick-buttons button {{
    background: #ffffff;
    border: 1px solid #00838f;
    color: #00838f;
    padding: 6px 10px;
    border-radius: 16px;
    font-size: 12px;
    cursor: pointer;
  }}
  .quick-buttons button:hover {{ background: #00838f; color: white; }}
  .chat-input {{ display: flex; border-top: 1px solid #ddd; padding: 10px; background: white; }}
  .chat-input input {{
    flex: 1; border: 1px solid #ccc; border-radius: 20px;
    padding: 10px 16px; font-size: 14px; outline: none;
  }}
  .chat-input input:focus {{ border-color: #00838f; }}
  .chat-input button {{
    background: #00838f; color: white; border: none; border-radius: 20px;
    padding: 10px 20px; margin-left: 8px; font-size: 14px; cursor: pointer;
  }}
  .chat-input button:hover {{ background: #006064; }}
</style>
</head>
<body>

<div class="chat-container">
  <div class="chat-header">
    <h1>SMART HOSPITAL ENQUIRY CHATBOT SYSTEM</h1>
    <p>Simple Reflex Agent &mdash; Rule-Based Keyword Matching</p>
  </div>

  <div class="chat-body" id="chatBody"></div>

  <div class="quick-buttons">
    <button onclick="quickSend('help')">help</button>
    {services_list}
    <button onclick="quickSend('exit')">exit</button>
  </div>

  <div class="chat-input">
    <input type="text" id="userInput" placeholder="Type your message..." autofocus>
    <button onclick="sendMessage()">Send</button>
  </div>
</div>

<script>
  // Knowledge Base (same as the Python dictionary above)
  const hospitalData = {js_data};

  const chatBody = document.getElementById("chatBody");
  const userInput = document.getElementById("userInput");
  let chatEnded = false;

  function addMessage(text, sender) {{
    const msg = document.createElement("div");
    msg.classList.add("message", sender);
    msg.textContent = text;
    chatBody.appendChild(msg);
    chatBody.scrollTop = chatBody.scrollHeight;
  }}

  function showServices() {{
    let list = "========== AVAILABLE SERVICES ==========\\n";
    for (let key in hospitalData) {{
      list += "- " + key.replace(/\\b\\w/g, c => c.toUpperCase()) + "\\n";
    }}
    list += "=========================================";
    addMessage(list, "bot");
  }}

  function processQuery(userQuery) {{
    userQuery = userQuery.toLowerCase();
    for (let keyword in hospitalData) {{
      if (userQuery.includes(keyword)) {{
        return hospitalData[keyword];
      }}
    }}
    return "Sorry, I could not understand your query. Please try 'help' for a list of topics.";
  }}

  function handleInput(text) {{
    if (chatEnded) return;
    addMessage(text, "user");
    const lower = text.toLowerCase();

    if (lower === "exit") {{
      addMessage("Thank you for using the Smart Hospital Enquiry Chatbot.", "bot");
      addMessage("Stay safe and have a good day!", "bot");
      chatEnded = true;
      userInput.disabled = true;
    }} else if (lower === "help") {{
      showServices();
    }} else {{
      addMessage(processQuery(text), "bot");
    }}
  }}

  function sendMessage() {{
    const text = userInput.value.trim();
    if (text === "") return;
    handleInput(text);
    userInput.value = "";
  }}

  function quickSend(text) {{
    userInput.value = text;
    sendMessage();
  }}

  userInput.addEventListener("keydown", function(e) {{
    if (e.key === "Enter") sendMessage();
  }});

  window.onload = function() {{
    addMessage("Type 'help' to view available services\\nType 'exit' to close the chatbot", "bot");
  }};
</script>

</body>
</html>
"""
    return html


# ------------------------------------------------------
# Start local web server and open browser
# ------------------------------------------------------
def run_server():
    handler = http.server.SimpleHTTPRequestHandler
    with socketserver.TCPServer(("", PORT), handler) as httpd:
        print(f"Server running at http://localhost:{PORT}/chatbot.html")
        httpd.serve_forever()


if __name__ == "__main__":
    print("=" * 45)
    print("   SMART HOSPITAL ENQUIRY CHATBOT SYSTEM")
    print("=" * 45)

    # Generate the HTML file
    with open("chatbot.html", "w", encoding="utf-8") as f:
        f.write(generate_html())

    # Start server in a background thread
    server_thread = threading.Thread(target=run_server, daemon=True)
    server_thread.start()

    # Open the chatbot in the default web browser
    webbrowser.open(f"http://localhost:{PORT}/chatbot.html")

    print("Chatbot is now running in your web browser.")
    print("Press CTRL+C to stop the server.")

    # Keep the main thread alive
    try:
        while True:
            pass
    except KeyboardInterrupt:
        print("\nServer stopped. Goodbye!")
