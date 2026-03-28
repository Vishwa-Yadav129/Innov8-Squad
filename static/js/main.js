// Chatbot Logic
function toggleChat() {
    const body = document.getElementById('chat-body');
    body.style.display = (body.style.display === 'none' || body.style.display === '') ? 'flex' : 'none';
}

function handleChatKey(event) {
    if (event.key === 'Enter') {
        sendMessage();
    }
}

async function sendMessage() {
    const input = document.getElementById('chat-input');
    const msg = input.value.trim();
    if (!msg) return;

    appendMessage(msg, 'user-msg');
    input.value = '';

    const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]').value;

    try {
        const response = await fetch('/chatbot/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken
            },
            body: JSON.stringify({ message: msg })
        });
        const data = await response.json();
        
        if (data.reply) {
            appendMessage(data.reply, 'bot-msg');
        } else {
            appendMessage("Sorry, I encountered an issue.", 'bot-msg');
        }
    } catch (error) {
        appendMessage("An error occurred. Please try again.", 'bot-msg');
    }
}

function appendMessage(text, className) {
    const div = document.createElement('div');
    div.className = className;
    div.textContent = text;
    const messages = document.getElementById('chat-messages');
    messages.appendChild(div);
    messages.scrollTop = messages.scrollHeight;
}

// Chart.js initialization
document.addEventListener('DOMContentLoaded', () => {
    if (document.getElementById('carbonChart') && typeof historyDates !== 'undefined' && typeof historyValues !== 'undefined') {
        const ctx = document.getElementById('carbonChart').getContext('2d');
        new Chart(ctx, {
            type: 'bar',
            data: {
                labels: historyDates,
                datasets: [{
                    label: 'Carbon Footprint (kg CO₂)',
                    data: historyValues,
                    backgroundColor: 'rgba(76, 175, 80, 0.6)',
                    borderColor: 'rgba(46, 125, 50, 1)',
                    borderWidth: 1,
                    borderRadius: 5,
                    hoverBackgroundColor: 'rgba(76, 175, 80, 0.9)'
                }]
            },
            options: {
                responsive: true,
                animation: {
                    duration: 1500,
                    easing: 'easeOutBounce'
                },
                scales: {
                    y: { 
                        beginAtZero: true,
                        grid: { color: 'rgba(0,0,0,0.05)' }
                    },
                    x: {
                        grid: { display: false }
                    }
                }
            }
        });
    }

    // html2canvas Logic
    const downloadBtn = document.getElementById('download-btn');
    if (downloadBtn) {
        downloadBtn.addEventListener('click', () => {
            const originalText = downloadBtn.textContent;
            downloadBtn.textContent = 'Generating...';
            const captureArea = document.getElementById('dashboard-capture');
            
            // To ensure Chart is fully rendered, add a slight timeout
            setTimeout(() => {
                html2canvas(captureArea, { scale: 2 }).then(canvas => {
                    const link = document.createElement('a');
                    link.download = 'ecotrack-report.png';
                    link.href = canvas.toDataURL();
                    link.click();
                    downloadBtn.textContent = originalText;
                }).catch(err => {
                    alert('Could not generate the report.');
                    downloadBtn.textContent = originalText;
                });
            }, 300);
        });
    }
});
