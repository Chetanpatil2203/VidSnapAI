import os

from flask import Flask, render_template, request, flash, redirect, url_for, send_from_directory
from dotenv import load_dotenv
from google import genai
from gtts import gTTS
from moviepy import ImageClip, AudioFileClip


# Load environment variables from .env
load_dotenv()


# Flask app and Gemini API setup
app = Flask(__name__)
app.secret_key = "my_secret_key"

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


# Home page
@app.route("/")
def home():
    return render_template("index.html")


# Create Reel: receive user input, generate AI script and voice
@app.route("/create", methods=["GET", "POST"])
def create():
    if request.method == "POST":

        prompt = request.form["prompt"]
        voice = request.form["voice"]
        images = request.files.getlist("images")

        print(prompt)
        print(voice)
        print(images)

        for image in images:
            print(image.filename)

        # Validate user input
        if prompt == "":
            flash("Please enter a prompt.", "warning")
            return redirect(url_for("create"))

        elif image.filename == "":
            flash("Please upload an image.", "danger")
            return redirect(url_for("create"))


        # Save uploaded image
        else:
            image.save("uploads/" + image.filename)


            # Generate Reel script using Gemini
            response = client.models.generate_content(
                model="gemini-3.5-flash",
                contents=f"""
                        Create a natural 15-second travel Reel about: {prompt}

                        Create exactly 4 scenes.

                        For each scene provide:
                        Visual: Describe what should be shown on screen.
                        Dialogue: Write only the natural words a person would speak.

                        Rules:
                        - Make it sound like a real travel creator speaking to the audience.
                        - Keep the dialogue short, natural, and conversational.
                        - The person should sound excited, curious, or emotional depending on the scene.
                        - Do not write "Scene 1", "Scene 2", etc. inside Dialogue.
                        - Do not include Visual, Dialogue, captions, hashtags, or instructions inside the spoken dialogue.
                        - Do not include music suggestions.
                        - Do not make the dialogue sound like an advertisement.
                        """
            )
            script = response.text


            # Convert AI-generated script into speech
            tts = gTTS(text=script, lang="en")
            tts.save("uploads/voice.mp3")

            # Combine image and audio into a video

            audio = AudioFileClip("uploads/voice.mp3")
            image_path ="uploads/" + image.filename
            video = ImageClip(image_path).with_duration(audio.duration)
            video = video.with_audio(audio)
            video.write_videofile(
                   "uploads/reel.mp4",
                    fps=24
                   )
            

            flash("Image uploaded successfully!", "success")
            return redirect(url_for("create"))

    return render_template("create.html")


# Display uploaded files in the gallery
@app.route("/gallery")
def gallery():
    images = os.listdir("uploads")
    print(images)

    return render_template("gallery.html", images=images)


# Allow browser to access uploaded files
@app.route("/uploads/<filename>")
def uploaded_file(filename):
    return send_from_directory(
        "uploads",
        filename,
        as_attachment=True
    )


# Start Flask application
if __name__ == "__main__":
    app.run(debug=True)