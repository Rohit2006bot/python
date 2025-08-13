from flask import Flask, request, jsonify

app = Flask(__name__)

# In-memory feedback storage
feedback_data = {}

# HTML + CSS + JS combined as a string
page_html = '''
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Workshop Feedback System</title>
  <style>
    /* Reset & base */
    * {
      box-sizing: border-box;
    }
    body {
      font-family: 'Poppins', sans-serif;
      background: linear-gradient(135deg, #667eea, #764ba2);
      margin: 0;
      padding: 0;
      color: #fff;
      display: flex;
      justify-content: center;
      align-items: flex-start;
      min-height: 100vh;
      padding: 2rem;
    }
    .container {
      background: #1a1a2e;
      border-radius: 12px;
      padding: 2rem 3rem;
      max-width: 500px;
      width: 100%;
      box-shadow: 0 8px 30px rgba(0,0,0,0.3);
      animation: fadeIn 1s ease forwards;
    }

    h1 {
      margin-bottom: 1.5rem;
      text-align: center;
      letter-spacing: 1.5px;
      font-family: 'Poppins', sans-serif;
    }

    form {
      display: flex;
      flex-direction: column;
      gap: 1.5rem;
    }

    label {
      font-weight: 600;
      margin-bottom: 0.5rem;
      display: block;
    }

    /* Stars rating */
    .stars {
      display: flex;
      flex-direction: row-reverse;
      justify-content: center;
      gap: 0.5rem;
    }

    .stars input[type="radio"] {
      display: none;
    }

    .stars label {
      font-size: 2.5rem;
      color: #444;
      cursor: pointer;
      transition: color 0.3s ease;
      user-select: none;
      position: relative;
      filter: drop-shadow(0 0 1px rgba(0,0,0,0.2));
    }

    .stars label::before {
      content: "★";
    }

    .stars input[type="radio"]:checked ~ label,
    .stars label:hover,
    .stars label:hover ~ label {
      color: #ffd700;
      text-shadow: 0 0 5px #ffd700;
      transform: scale(1.2);
      transition: all 0.25s ease;
    }

    textarea {
      resize: vertical;
      min-height: 80px;
      padding: 0.75rem;
      font-size: 1rem;
      border-radius: 8px;
      border: none;
      outline: none;
      font-family: inherit;
      transition: background-color 0.3s ease;
    }
    textarea:focus {
      background-color: #333;
    }

    button {
      background: #764ba2;
      color: white;
      padding: 0.75rem;
      font-weight: 600;
      font-size: 1.1rem;
      border: none;
      border-radius: 10px;
      cursor: pointer;
      box-shadow: 0 6px 10px rgba(118,75,162,0.7);
      transition: background-color 0.3s ease, transform 0.2s ease;
    }
    button:hover {
      background: #667eea;
      transform: scale(1.05);
      box-shadow: 0 8px 20px rgba(102,126,234,0.8);
    }

    .feedback-display {
      margin-top: 2rem;
      background: #222;
      padding: 1.5rem;
      border-radius: 10px;
      max-height: 300px;
      overflow-y: auto;
      animation: fadeIn 0.7s ease forwards;
    }

    .feedback-display h2 {
      margin-top: 0;
      text-align: center;
      margin-bottom: 1rem;
    }

    .average-rating {
      font-size: 2.2rem;
      color: #ffd700;
      text-align: center;
      margin-bottom: 1rem;
      user-select: none;
    }

    .comment {
      background: #333;
      padding: 0.75rem 1rem;
      border-radius: 8px;
      margin-bottom: 1rem;
      font-size: 1rem;
      line-height: 1.4;
      position: relative;
      animation: slideIn 0.5s ease forwards;
    }

    /* Animations */
    @keyframes fadeIn {
      from {opacity: 0; transform: translateY(20px);}
      to {opacity: 1; transform: translateY(0);}
    }
    @keyframes slideIn {
      from {opacity: 0; transform: translateX(-20px);}
      to {opacity: 1; transform: translateX(0);}
    }
  </style>
</head>
<body>
  <div class="container">
    <h1>Workshop Feedback</h1>

    <form id="feedbackForm" method="POST" action="/submit_feedback">
      <input type="hidden" name="workshop_id" value="WS101" />

      <label for="rating">Rate the Workshop:</label>
      <div class="stars">
        <input type="radio" id="star5" name="rating" value="5" required />
        <label for="star5" title="5 stars"></label>

        <input type="radio" id="star4" name="rating" value="4" />
        <label for="star4" title="4 stars"></label>

        <input type="radio" id="star3" name="rating" value="3" />
        <label for="star3" title="3 stars"></label>

        <input type="radio" id="star2" name="rating" value="2" />
        <label for="star2" title="2 stars"></label>

        <input type="radio" id="star1" name="rating" value="1" />
        <label for="star1" title="1 star"></label>
      </div>

      <label for="comment">Your Comment (optional):</label>
      <textarea id="comment" name="comment" placeholder="Write your feedback..."></textarea>

      <button type="submit">Submit Feedback</button>
    </form>

    <div class="feedback-display" id="feedbackDisplay">
      <h2>Feedback Summary</h2>
      <div class="average-rating" id="avgRating">Average Rating: -</div>
      <div id="commentsList">No feedback yet.</div>
    </div>
  </div>

  <script>
    const workshopId = "WS101";
    const avgRatingElem = document.getElementById("avgRating");
    const commentsList = document.getElementById("commentsList");
    const feedbackForm = document.getElementById("feedbackForm");

    async function fetchFeedback() {
      const res = await fetch(`/get_feedback/${workshopId}`);
      const data = await res.json();

      avgRatingElem.textContent = `Average Rating: ${data.average_rating.toFixed(2)} ⭐ (${data.count} feedback${data.count !== 1 ? 's' : ''})`;

      if(data.comments.length === 0) {
        commentsList.innerHTML = '<p>No comments yet.</p>';
      } else {
        commentsList.innerHTML = '';
        data.comments.forEach(comment => {
          const div = document.createElement('div');
          div.classList.add('comment');
          div.textContent = comment;
          commentsList.appendChild(div);
        });
      }
    }

    fetchFeedback();

    feedbackForm.addEventListener('submit', async function(e) {
      e.preventDefault();

      const formData = new FormData(feedbackForm);

      if(!formData.get('rating')) {
        alert('Please select a rating!');
        return;
      }

      await fetch('/submit_feedback', {
        method: 'POST',
        body: formData
      });

      feedbackForm.reset();
      fetchFeedback();
    });
  </script>
</body>
</html>
'''

@app.route('/')
def index():
    return page_html

@app.route('/submit_feedback', methods=['POST'])
def submit_feedback():
    workshop_id = request.form.get('workshop_id', 'WS101')
    rating = request.form.get('rating')
    comment = request.form.get('comment', '').strip()

    if not rating:
        return "Rating is required!", 400

    rating = int(rating)

    if workshop_id not in feedback_data:
        feedback_data[workshop_id] = []

    feedback_data[workshop_id].append({"rating": rating, "comment": comment})

    # Return success response
    return '', 204

@app.route('/get_feedback/<workshop_id>')
def get_feedback(workshop_id):
    feedbacks = feedback_data.get(workshop_id, [])
    if not feedbacks:
        avg_rating = 0
    else:
        avg_rating = sum(f["rating"] for f in feedbacks) / len(feedbacks)
    comments = [f["comment"] for f in feedbacks if f["comment"]]

    return jsonify({
        "average_rating": round(avg_rating, 2),
        "comments": comments,
        "count": len(feedbacks)
    })

if __name__ == '__main__':
    app.run(debug=True)
