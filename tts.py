import asyncio
import pygame
import edge_tts
import os
from dotenv import dotenv_values
import random

env_vars = dotenv_values(".env")
AssistantVoice = env_vars.get("AssistantVoice")

async def TextToAudioFile(text) -> None:
    file_path = r"Data/speech.mp3"

    if os.path.exists(file_path):
        os.remove(file_path)

    communicate = edge_tts.Communicate(text, AssistantVoice, pitch='-5Hz', rate='-0%')
    await communicate.save(r'Data\speech.mp3')

def TTS(Text, func=lambda r=None: True):
    try:
        asyncio.run(TextToAudioFile(Text))

        pygame.mixer.init()
        pygame.mixer.music.load(r'Data\speech.mp3')
        pygame.mixer.music.play()

        while pygame.mixer.music.get_busy():
            if func() == False:
                break
            pygame.time.Clock().tick(10)

        return True

    except Exception as e:
        print(f"Error in TTS: {e}")

    finally:
        try:
            func(False)
            pygame.mixer.music.stop()
            pygame.mixer.quit()

        except Exception as e:
            print(f"Error in finalizing TTS: {e}")

def TextToSpeech(Text, func=lambda r=None: True, full_read=False):
    Data = str(Text).split(".")
    responses = [
        "The rest of the result has been printed to the screen, kindly check it out sir.",
        "The rest of the text is now on the screen, sir, please check it.",
        "You can see the rest of the text on the screen, sir.",
        "The remaining part of the text is now on the screen, sir.",
        "Sir, you'll find more text on the screen for you to see.",
        "The rest of the answer is now on the screen, sir.",
        "Sir, please look at the screen, the rest of the answer is there.",
        "You'll find the complete answer on the screen, sir.",
        "The next part of the text is on the screen, sir.",
        "Sir, please check the screen for more information.",
        "There's more text on the screen for you, sir.",
        "Sir, take a look at the screen for additional text.",
        "You'll find more to read on the screen, sir.",
        "Sir, check the screen for the rest of the text.",
        "The screen has the rest of the text, sir.",
        "There's more to see on the screen, sir, please look.",
        "Sir, the screen holds the continuation of the text.",
        "You'll find the complete answer on the screen, kindly check it out sir.",
        "Please review the screen for the rest of the text, sir.",
        "Sir, look at the screen for the complete answer."
    ]

    if full_read:
        TTS(Text, func)
    elif len(Data) > 4 and len(Text) >= 250:
        TTS(" ".join(Text.split(".")[0:2]) + ". " + random.choice(responses), func)
    else:
        TTS(Text, func)

def ReadMatchedResumes(resume_summaries, func=lambda r=None: True):
    for summary in resume_summaries:
        TTS(summary, func)