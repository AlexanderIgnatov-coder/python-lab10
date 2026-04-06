import requests
import json
import random
import pyttsx3
import pyaudio
from vosk import Model, KaldiRecognizer

API_URL = "https://cdn.jsdelivr.net/npm/@fawazahmed0/currency-api@latest/v1/currencies/rub.json"
MODEL_PATH = "model"

tts_engine = pyttsx3.init()
tts_engine.setProperty('rate', 150)
tts_engine.setProperty('volume', 0.9)

def speak(text):
    print(f"[Ассистент]: {text}")
    tts_engine.say(text)
    tts_engine.runAndWait()

def fetch_currency_data():
    try:
        response = requests.get(API_URL, timeout=10)
        response.raise_for_status()
        data = response.json()
        if "rub" in data:
            return data["rub"]
        else:
            return data
    except requests.exceptions.RequestException as e:
        speak("Ошибка при получении данных о курсах валют.")
        print(f"Ошибка API: {e}")
        return None

def get_rub_to_usd():
    data = fetch_currency_data()
    if data and "usd" in data:
        return data["usd"]
    return None

def get_rub_to_eur():
    data = fetch_currency_data()
    if data and "eur" in data:
        return data["eur"]
    return None

def get_random_currency():
    data = fetch_currency_data()
    if not data:
        return None, None
    currencies = [k for k in data.keys() if k != "rub" and k != "date" and k != "rub"]
    if not currencies:
        return None, None
    random_cur = random.choice(currencies)
    rate = data[random_cur]
    return random_cur.upper(), rate

def save_all_currencies():
    data = fetch_currency_data()
    if not data:
        return False
    try:
        with open("currencies.txt", "w", encoding="utf-8") as f:
            f.write("Курсы валют к RUB (1 единица валюты = X RUB):\n")
            f.write(f"Дата: {data.get('date', 'неизвестно')}\n\n")
            for currency, rate in data.items():
                if currency != "date":
                    f.write(f"{currency.upper()}: {rate} RUB\n")
        speak("Курсы валют сохранены в файл currencies.txt")
        return True
    except Exception as e:
        speak("Ошибка при сохранении файла.")
        print(f"Ошибка записи: {e}")
        return False

def init_recognizer():
    try:
        model = Model(MODEL_PATH)
        recognizer = KaldiRecognizer(model, 16000)
        return recognizer
    except Exception as e:
        print(f"Ошибка загрузки модели Vosk: {e}")
        print("Убедитесь, что папка 'model' существует и содержит файлы модели")
        return None

def listen_command(recognizer):
    p = pyaudio.PyAudio()
    stream = p.open(format=pyaudio.paInt16,
                    channels=1,
                    rate=16000,
                    input=True,
                    frames_per_buffer=4000)
    
    print("Слушаю команду...")
    speak("Слушаю")
    
    frames = []
    
    try:
        while True:
            data = stream.read(4000, exception_on_overflow=False)
            frames.append(data)
            
            if recognizer.AcceptWaveform(data):
                result = json.loads(recognizer.Result())
                text = result.get("text", "").strip()
                if text:
                    stream.stop_stream()
                    stream.close()
                    p.terminate()
                    return text.lower()
    except KeyboardInterrupt:
        print("\nПрерывание")
    finally:
        stream.stop_stream()
        stream.close()
        p.terminate()
    
    return ""

def process_command(cmd):
    cmd = cmd.lower()
    
    if cmd == "доллар":
        rate = get_rub_to_usd()
        if rate:
            speak(f"Курс доллара: один доллар равен {rate} рублей.")
        else:
            speak("Не удалось получить курс доллара.")
    
    elif cmd == "евро":
        rate = get_rub_to_eur()
        if rate:
            speak(f"Курс евро: один евро равен {rate} рублей.")
        else:
            speak("Не удалось получить курс евро.")
    
    elif cmd == "сохранить":
        save_all_currencies()
    
    elif cmd == "случайный":
        currency, rate = get_random_currency()
        if currency and rate:
            speak(f"Случайная валюта: {currency}. Один {currency} равен {rate} рублей.")
        else:
            speak("Не удалось получить случайную валюту.")
    
    else:
        speak("Команда не распознана. Попробуйте: доллар, евро, сохранить, случайный.")

def main():
    print("Голосовой ассистент (валюты) запущен.")
    speak("Ассистент по курсам валют запущен. Скажите команду.")
    
    recognizer = init_recognizer()
    if recognizer is None:
        print("Не удалось загрузить распознаватель речи. Завершение работы.")
        return
    
    while True:
        command = listen_command(recognizer)
        if command:
            print(f"[Распознано]: {command}")
            if command in ["пока"]:
                speak("пока")
                break
            process_command(command)

if __name__ == "__main__":
    main()