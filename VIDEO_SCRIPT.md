# Demo Video Script (Duration: ~2-3 Minutes)

**[Scene 1: Opening - Introduction]**
*(Screen shows the Title Slide of your PPT)*

**Speaker**: "Hello everyone. This is [Your Name]. Today I am going to present my final project: The Real-time Financial Sentiment Analysis Dashboard."

**Speaker**: "In the fast-paced financial market, investors are flooded with news every second. My goal was to build a tool that uses Natural Language Processing to automatically classify this news as Positive, Negative, or Neutral, helping us understand market sentiment instantly."

---

**[Scene 2: Code Walkthrough (Brief)]**
*(Switch screen to VS Code, showing the project structure)*

**Speaker**: "Let's look at the implementation. I structured the project into three main parts:"

*(Highlight `src/train_model.py`)*
**Speaker**: "First, the `train_model.py`. Here, I used the Financial Phrasebank dataset. I performed text preprocessing using NLTK—removing stopwords and punctuation—and then used TF-IDF for vectorization. The model I chose is Logistic Regression, which achieved an 82% accuracy, making it efficient for real-time tasks."

*(Highlight `src/app.py`)*
**Speaker**: "Second, the `app.py`. This is the core application built with Streamlit. It loads our trained model and integrates with the Yahoo Finance API to fetch live news."

---

**[Scene 3: The Demo - Running the App]**
*(Switch screen to the Browser showing the running Streamlit App)*

**Speaker**: "Now, let's see it in action."

*(Action: Type 'AAPL' into the sidebar input box)*
**Speaker**: "I'll enter 'AAPL' for Apple Inc. The system now fetches the latest headlines from the internet..."

*(Action: Wait for results to load, scroll down through the news list)*
**Speaker**: "As you can see, the model analyzes each headline. Green indicates positive news, like earnings growth, while Red would indicate negative news. Grey is neutral."

*(Action: Point to the Pie Chart)*
**Speaker**: "On the right, we have a summary dashboard. For Apple today, the sentiment is mostly [Positive/Neutral], which gives us a quick snapshot of the market mood."

---

**[Scene 4: Manual Test & Conclusion]**
*(Action: Scroll down to the 'Manual Text Analysis' section)*

**Speaker**: "I also added a manual test feature. Let's try a custom sentence: 'The company reported a huge loss due to supply chain issues.'"

*(Action: Click 'Analyze' button)*
**Speaker**: "The model correctly identifies this as **NEGATIVE**."

**Speaker**: "In conclusion, this project demonstrates how we can bridge Machine Learning with web development to create practical financial tools. Thank you for watching."

**[End of Video]**
