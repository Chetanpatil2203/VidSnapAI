import os

from flask import Flask, render_template, request, flash, redirect, url_for, send_from_directory
from dotenv import load_dotenv
from google import genai
from moviepy import ImageClip, AudioFileClip,  concatenate_videoclips, CompositeAudioClip
from elevenlabs.client import ElevenLabs
from moviepy.video.fx import CrossFadeIn
from moviepy.audio.fx import AudioFadeIn, AudioFadeOut
from faster_whisper import WhisperModel


# Load environment variables from .env
load_dotenv()

elevenlabs = ElevenLabs(
    api_key=os.getenv("ELEVENLABS_API_KEY")
)

whisper_model = WhisperModel(
    "base",
    device="cpu",
    compute_type="int8"
)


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
        if voice == "male":
                voice_id = "Av9Cwn4YQQSfxiW6aYlI"
        else:
                voice_id = "Rpyo54jr7eJdrjI7fN39"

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

        elif not images or all(image.filename == "" for image in images):
            flash("Please upload at least one image.", "danger")
            return redirect(url_for("create"))


        # Save uploaded image
        else:

    # Save every uploaded image
            for image in images:
                 image.save("uploads/" + image.filename)

    # Generate Reel script using Gemini
    # Generate Reel script using Gemini

            # Generate Reel script using Gemini
            response = client.models.generate_content(
                    model="gemini-3.5-flash",
                    contents=f"""
                            Create a natural and engaging voiceover for a short social media Reel about:

                            {prompt}

                            Write it like a real person is casually talking to the audience.

                            Requirements:
                            - Start with a strong but natural hook.
                            - Use simple everyday English.
                            - Sound human, warm, and conversational.
                            - Use short sentences.
                            - Add natural pauses using commas and periods.
                            - Add emotion that matches the topic.
                            - Make the narration feel personal and relatable.
                            - Avoid formal or complicated language.
                            - Avoid sounding like an AI or a news reporter.
                            - Create a small emotional story or feeling.
                            - End with a memorable thought.
                            - Write approximately 60–80 words.

                            IMPORTANT:
                            - Return ONLY the words the narrator should speak.
                            - Do NOT write Scene 1, Scene 2, etc.
                            - Do NOT write Visual:
                            - Do NOT write Voiceover:
                            - Do NOT describe the images.
                            - Do NOT include instructions.
                            - Do NOT include captions.
                            - Do NOT include hashtags.
                            - Do NOT include music suggestions.
                            - Do NOT use quotation marks.
                            - Do NOT explain anything.

                            The final text must sound natural when spoken aloud by an AI voice.
                            """
            )
            script = response.text


            # Convert AI-generated script into speech
            audio = elevenlabs.text_to_speech.convert(
                   voice_id=voice_id,
                   text=script,
                   model_id="eleven_multilingual_v2"
            )

            with open("uploads/voice.mp3", "wb") as f:
                for chunk in audio:
                    f.write(chunk)

            # Transcribe voice with Whisper
            segments, info = whisper_model.transcribe(
                "uploads/voice.mp3",
                word_timestamps=True
            )

            segments = list(segments)

            print("Whisper transcription completed!")
            for segment in segments:
                print(
                    f"{segment.start:.2f}s → {segment.end:.2f}s : {segment.text}"
                )      

            # Combine image and audio into a video

            audio = AudioFileClip("uploads/voice.mp3")
            music = AudioFileClip("uploads/background_music.mp3")

            music = music.with_duration(audio.duration)
            music = music.with_volume_scaled(0.15)

            # Smooth music fade in and fade out
            music = music.with_effects([
                    AudioFadeIn(1),
                    AudioFadeOut(1)
            ])

            final_audio = CompositeAudioClip([audio, music])

            clips = []

            # Divide the voice duration equally between all images
            duration_per_image = audio.duration / len(images)

            TARGET_WIDTH = 736
            TARGET_HEIGHT = 1308

            for image in images:
                image_path = "uploads/" + image.filename
                clip = ImageClip(image_path)

                # Resize image to the Reel height
                clip = clip.resized(height=TARGET_HEIGHT)

                # Crop if image is wider than our Reel
                if clip.w > TARGET_WIDTH:
                       clip = clip.cropped(
                              x_center=clip.w / 2,
                              width=TARGET_WIDTH
                        )

                
                # Resize if image is narrower than our Reel
                if clip.w < TARGET_WIDTH:
                         clip = clip.resized(width=TARGET_WIDTH)

                # Final crop to exact Reel size
                clip = clip.cropped(
                    x_center=clip.w / 2,
                    y_center=clip.h / 2,
                    width=TARGET_WIDTH,
                    height=TARGET_HEIGHT
                )   

                 # Show this image for 4 seconds
                clip = clip.with_duration(duration_per_image)

                clip = clip.resized(
                    lambda t: 1 + 0.03 * (t / duration_per_image)
                )
                clips.append(clip)

            # Add smooth crossfade between images
            for i in range(1, len(clips)):
                clips[i] = clips[i].with_effects([
                    CrossFadeIn(0.5)
                ])

            # Combine all clips
            video = concatenate_videoclips(
                clips,
                method="compose",
                padding=-0.5
            ) 
            

            video = video.with_audio(final_audio)   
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


