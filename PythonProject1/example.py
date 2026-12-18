"""def showBalance(balance):
    print(f"Your current balance is: P{balance:.2f}")


def deposit():
    amount = float(input("Enter amount to deposit: "))

    if amount < 0:
        print("Invalid amount. Please enter a positive amount.")
        return 0
    else:
        return amount


def withdraw(balance):
    withdrawn = float(input("Enter amount to withdraw: "))

    if withdrawn > balance:
        print("Invalid amount. Cannot be greater than your current balance.")
        return 0
    elif withdrawn < 0:
        print("Invalid amount. Amount cannot be negative.")
        return 0
    else:
        return withdrawn


def main():
    balance = 0
    isRunning = True

    while isRunning:
        print("------------------------")
        print("Simple Banking Program")
        print("------------------------")

        print("1. Show Balance")
        print("2. Deposit")
        print("3. Withdraw")
        print("4. Exit Program")
        print()

        choice = input("Enter your choice: ")

        if choice == "1":
            showBalance(balance)
        elif choice == "2":
            balance += deposit()
        elif choice == "3":
            balance -= withdraw(balance)
        elif choice == "4":
            isRunning = False
        else:
            print("Invalid choice")

    print("Program Terminated.")


if __name__ == "__main__":
    main()
"""


"""
import random

def spinRow():
    symbols = ["🤑", "👨🏿", "💀", "🔔", "⭐"]

    return [random.choice(symbols) for _ in range(3)]

def printRow(row):
    print("***************")
    print(" | ".join(row))
    print("***************")

def getPayOut(row, bet):
    if row[0] == row[1] == row[2]:
        if row[0] == '🤑':
            return bet * 3
        elif row[0] == '👨🏿':
            return bet * 2
        elif row[0] == '💀':
            return bet * 4
        elif row[0] == '🔔':
            return bet * 7
        elif row[0] == '⭐':
            return bet * 10

    return 0

def main():
    balance = 100

    print("--------------------------------")
    print("      Welcome to Gambling!      ")
    print("Symbols: 🤑 | 👨🏿 | 💀 | 🔔 | ⭐")
    print("--------------------------------")

    while balance > 0:
        print(f"Current balance: P{balance:.2f}")

        bet = input("Enter your bet: ")

        if not bet.isdigit():
            print("Invalid input. Try again.")
            continue

        bet = int(bet)

        if bet > balance:
            print("Invalid Amount. Bet Cannot be Greater than Current Balance.")
            continue

        if bet <= 0:
            print("Invalid Amount. Bet must be greater than 0.")
            continue

        balance -= bet

        row = spinRow()
        print("Spinning...\n")
        printRow(row)

        payout = getPayOut(row, bet)

        if payout > 0:
            print(f"You won {payout}.")
        else:
            print(f"You lost the round.")

        balance += payout

        playAgain = input("Do you want to play again? (Y/N): ").lower()

        if playAgain != "y":
            break

    print("----------------------------------------")
    print(f"Game Over. Final Balance: {balance:.2f}")
    print("----------------------------------------")





if __name__ == "__main__":
    main()
"""

"""
import random
import string

chars = " " + string.punctuation + string.digits + string.ascii_letters
chars = list(chars)
key = chars.copy()

random.shuffle(key)

#print(f"chars: {chars}")
#print(f"keys : {key}")

#Encryption
plainText = input("Enter your text to be encrypted: ")
cipherText = ""

for char in plainText:
    index = chars.index(char)
    cipherText += key[index]

print(f"Original text: {plainText}")
print(f"Encrypted text: {cipherText}")

#Decryption
cipherText = input("Enter your text to be decrypted: ")
plainText = ""

for char in cipherText:
    index = key.index(char)
    plainText += chars[index]

print(f"Encrypted text: {cipherText}")
print(f"Decrypted text: {plainText}")
"""


"""
import random
import string

words = ("ian", "ashley", "ledesma", "cruz", "kehn", "nigga")

#dictionary key:()
hangmanArt = {
    0: ("   ",
        "   ",
        "   "),
    1: (" o ",
        "   ",
        "   "),
    2: (" o ",
        " | ",
        "   "),
    3: (" o ",
        "/| ",
        "   "),
    4: (" o ",
        "/|\\",
        "   "),
    5: (" o ",
        "/|\\",
        "/  "),
    6: (" o ",
        "/|\\",
        "/ \\")
}

def displayMan(wrongGuess):
    print("-------------------")
    for line in hangmanArt[wrongGuess]:
        print(line)
    print("-------------------")

def displayHint(hint):
    print(" ".join(hint))

def displayAnswer(answer):
    print(" ".join(answer))

def main():
    answer = random.choice(words)
    hint = ["_"] * len(answer)
    wrongGuess = 0
    guessedLetters = set()
    isRunning = True

    while isRunning:
        displayMan(wrongGuess)
        displayHint(hint)
        guess = input("Guess the letter: ").lower()

        if len(guess) != 1 or not guess.isalpha():
            print("Invalid input. Try again.")
            continue

        if guess in guessedLetters:
            print(f"You already guessed the letter: {guess}")
            continue

        guessedLetters.add(guess)


        if guess in answer:
            for i in range(len(answer)):
                if answer[i] == guess:
                    hint[i] = guess
        else:
            wrongGuess += 1

        if "_" not in hint:
            displayMan(wrongGuess)
            displayAnswer(answer)
            print("You guessed the word!")
            isRunning = False
        elif wrongGuess >= len(hangmanArt) - 1:
            displayMan(wrongGuess)
            displayAnswer(answer)
            print("Game Over! You have failed to guess the word.")
            isRunning = False




if __name__ == '__main__':
    main()
"""


"""
import os
import time
import datetime
import pygame

def setAlarm(alarmTime):
    print(F"Setting alarm to {alarmTime}")
    soundFile = "Kuntry Boy - Anno Domini Beats.mp3"
    isRunning = True

    while isRunning:
        currentTime = datetime.datetime.now().strftime("%H:%M:%S")
        print(currentTime)

        if alarmTime == currentTime:
            print("Aye wake up, son 👨🏿")

            pygame.mixer.init()
            pygame.mixer.music.load(soundFile)
            pygame.mixer.music.play()

            while pygame.mixer.music.get_busy():
                time.sleep(1)

            isRunning = False

        time.sleep(1)

if __name__ == '__main__':
    alarmTime = input("Enter alarm time (HH:MM:SS):  ")
    setAlarm(alarmTime)
    """

"""
import sys
from PyQt5.QtWidgets import (QApplication, QMainWindow,
                             QPushButton, QWidget, QHBoxLayout)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Python")
        self.button1 = QPushButton("#1")
        self.button2 = QPushButton("#2")
        self.button3 = QPushButton("#3")
        self.initUI()

    def initUI(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        hbox = QHBoxLayout()
        hbox.addWidget(self.button1)
        hbox.addWidget(self.button2)
        hbox.addWidget(self.button3)

        central_widget.setLayout(hbox)

        self.button1.setObjectName("button1")
        self.button2.setObjectName("button2")
        self.button3.setObjectName("button3")

        self.setStyleSheet("""
            QPushButton{
                font-size: 30px;
                font-family: Verdana;
                padding: 15px 75px;
                margin: 10px;
                border: 2px solid pink;
                border-radius: 15px;
            }

            QPushButton#button1{
                background-color: hsl(297,77%,53%);
            }

            QPushButton#button2{
                background-color: hsl(24, 79%, 54%);
            }

            QPushButton#button3{
                background-color: hsl(0, 76%, 55%);
            }

            QPushButton#button1:hover{
                background-color: hsl(297,77%,73%);
            }

            QPushButton#button2:hover{
                background-color: hsl(24, 79%, 74%);
            }

            QPushButton#button3:hover{
                background-color: hsl(0, 76%, 75%);
            }

        """)


def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
"""

"""
import sys
from PyQt5.QtWidgets import QApplication, QWidget, QLabel, QVBoxLayout
from PyQt5.QtCore import QTimer, QTime, Qt
from PyQt5.QtGui import QFont, QFontDatabase

class DigitalClock(QWidget):
    def __init__(self):
        super().__init__()
        self.time_label = QLabel(self)
        self.timer = QTimer(self)
        self.initUI()

    def initUI(self):
        self.setWindowTitle("Digital Clock")
        self.setGeometry(220, 300, 1500, 500)

        vbox = QVBoxLayout()
        vbox.addWidget(self.time_label)
        self.setLayout(vbox)

        self.time_label.setAlignment(Qt.AlignCenter)

        self.time_label.setStyleSheet("color: hsl(116, 100%, 50%);"
                                      "font-weight: bold;"
                                      "font-size: 200px;"
                                      )
        self.setStyleSheet("background-color: black;")

        font_id = QFontDatabase.addApplicationFont("DS-DIGIT.TTF")
        font_family = QFontDatabase.applicationFontFamilies(font_id)[0]
        my_font = QFont(font_family, 150)
        self.time_label.setFont(my_font)

        self.timer.timeout.connect(self.update_time)
        self.timer.start(1000)

        self.update_time()

    def update_time(self):
        current_time = QTime.currentTime().toString("hh:mm:ss AP")
        self.time_label.setText(current_time)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    clock = DigitalClock()
    clock.show()
    sys.exit(app.exec_())
"""

"""
import sys
from PyQt5.QtWidgets import (QApplication, QWidget,
                             QLabel, QVBoxLayout, QHBoxLayout, QPushButton)
from PyQt5.QtCore import QTimer, QTime, Qt


class Stopwatch(QWidget):
    def __init__(self):
        super().__init__()
        self.time = QTime(0, 0, 0, 0)
        self.time_label = QLabel("00:00:00.00", self)
        self.start_button = QPushButton("Start", self)
        self.stop_button = QPushButton("Stop", self)
        self.reset_button = QPushButton("Reset", self)
        self.timer = QTimer(self)
        self.initUI()

    def initUI(self):
        self.setGeometry(700, 50, 500, 500)
        self.setWindowTitle("Stopwatch")

        vbox = QVBoxLayout()
        vbox.addWidget(self.time_label)
        self.setLayout(vbox)

        self.time_label.setAlignment(Qt.AlignCenter)

        hbox = QHBoxLayout()
        hbox.addWidget(self.start_button)
        hbox.addWidget(self.stop_button)
        hbox.addWidget(self.reset_button)

        vbox.addLayout(hbox)

        self.setStyleSheet("""
            QPushButton, QLabel {
                padding: 10px;
                font-weight: bold;
                font-family: Calibri;
            }

            QPushButton{
                border: 1px solid blue;
                border-radius: 10px;
                font-size: 50px;
            }

            QLabel{
                font-size: 120px;
                background-color: rgb(24, 120, 133);
                border-radius: 50px;
            }
        """)

        self.start_button.clicked.connect(self.start)
        self.stop_button.clicked.connect(self.stop)
        self.reset_button.clicked.connect(self.reset)
        self.timer.timeout.connect(self.update_display)

    def start(self):
        self.timer.start(10)

    def stop(self):
        self.timer.stop()

    def reset(self):
        self.timer.stop()
        self.time = QTime(0, 0, 0, 0)
        self.time_label.setText(self.format_time(self.time))

    def format_time(self, time):
        hours = time.hour()
        minutes = time.minute()
        seconds = time.second()
        milliseconds = time.msec() // 10
        return f"{hours:02}:{minutes:02}:{seconds:02}.{milliseconds:02}"

    def update_display(self):
        self.time = self.time.addMSecs(10)
        self.time_label.setText(self.format_time(self.time))


if __name__ == '__main__':
    app = QApplication(sys.argv)
    stopwatch = Stopwatch()
    stopwatch.show()
    sys.exit(app.exec_())
        """

        """
        import sys
        import requests
        from PyQt5.QtWidgets import (QApplication, QWidget, QLabel,
                                     QLineEdit, QPushButton, QVBoxLayout)
        from PyQt5.QtCore import Qt
        
        #API: 619d6bc71dc03bf6daeb7574698f9c91
        
        class WeatherApp(QWidget):
            def __init__(self):
                super().__init__()
                self.city_label = QLabel("Enter city name: ", self)
                self.city_input = QLineEdit(self)
                self.get_weather_button = QPushButton("Get Weather", self)
                self.temperature_label = QLabel(self)
                self.emoji_label = QLabel(self)
                self.description_label = QLabel(self)
                self.initUI()
        
            def initUI(self):
                self.setWindowTitle("Weather App")
        
                vbox = QVBoxLayout()
                vbox.addWidget(self.city_label)
                vbox.addWidget(self.city_input)
                vbox.addWidget(self.get_weather_button)
                vbox.addWidget(self.temperature_label)
                vbox.addWidget(self.emoji_label)
                vbox.addWidget(self.description_label)
        
                self.setLayout(vbox)
        
                self.city_label.setAlignment(Qt.AlignCenter)
                self.city_input.setAlignment(Qt.AlignCenter)
                self.temperature_label.setAlignment(Qt.AlignCenter)
                self.emoji_label.setAlignment(Qt.AlignCenter)
                self.description_label.setAlignment(Qt.AlignCenter)
        
                self.city_label.setObjectName("city_label")
                self.city_input.setObjectName("city_input")
                self.get_weather_button.setObjectName("get_weather_button")
                self.temperature_label.setObjectName("temperature_label")
                self.emoji_label.setObjectName("emoji_label")
                self.description_label.setObjectName("description_label")
        
                self.setStyleSheet("""
QLabel, QPushButton
{
    font - family: calibri;
}

QLabel
# city_label{
font - size: 40
px;
font - weight: bold;
font - style: italic;
}

QLineEdit
# city_input{
font - size: 40
px;
}

QPushButton
# get_weather_button{
font - size: 40
px;
font - weight: bold;
}

QLabel
# temperature_label{
font - size: 70
px;
}

QLabel
# emoji_label{
font - size: 100
px;
font - family: segoe
ui
emoji;
}

QLabel
# description_label{
font - size: 50
px;
}
""")

self.get_weather_button.clicked.connect(self.get_weather)

def get_weather(self):

api_key = "619d6bc71dc03bf6daeb7574698f9c91"
city = self.city_input.text()
url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}"

try:
    response = requests.get(url)
    response.raise_for_status()
    data = response.json()

    if data["cod"] == 200:
        self.display_weather(data)
except requests.exceptions.HTTPError as http_err:
    match response.status_code:
        case 400:
            self.display_error("Bad Request\nCheck Input.")
        case 401:
            self.display_error("Unauthorized\nInvalid API Key.")
        case 403:
            self.display_error("Access Denied\nForbidden.")
        case 404:
            self.display_error("City Not Found. Try Again")
        case 500:
            self.display_error("Internal Server Error\nTry Again Later.")
        case 502:
            self.display_error("Bad Gateway\nInvalid Response from the Server.")
        case 503:
            self.display_error("Service Unavailable\nServer is Down.")
        case 504:
            self.display_error("Gateway Timeout\nNo Response from Server .")
        case _:
            self.display_error(f"HTTP Error occured\n{http_err}")

except requests.exceptions.ConnectionError:
    self.display_error("Connection Error\nCheck your Internet Connection.")
except requests.exceptions.Timeout:
    self.display_error("Timeout Error. The Request Timeout.")
except requests.exceptions.TooManyRedirects:
    self.display_error("Too Many Redirects\nCheck URL.")
except requests.exceptions.RequestException as req_err:
    self.display_error(f"Something Went Wrong. {req_err}")



def display_error(self, message):
self.temperature_label.setStyleSheet("font-size: 40px;")
self.temperature_label.setText(message)
self.emoji_label.clear()
self.description_label.clear()


def display_weather(self, data):
self.temperature_label.setStyleSheet("font-size: 70px;")
temperature_k = data["main"]["temp"]
temperature_c = temperature_k - 273.15
weather_id = data["weather"][0]["id"]
weather_description = data["weather"][0]["description"]


self.temperature_label.setText(f"{temperature_c:.0f}℃")
self.emoji_label.setText(self.get_weather_emoji(weather_id))
self.description_label.setText(weather_description.title())

@staticmethod
def get_weather_emoji(weather_id):
if 200 <= weather_id <= 232:
    return "⛈️"
elif 300 <= weather_id <= 321:
    return "☁️"
elif 500 <= weather_id <= 531:
    return "🌧️"
elif 600 <= weather_id <= 622:
    return "❄️"
elif 701 <= weather_id <= 741:
    return "🌫️"
elif weather_id == 762:
    return "🌋"
elif weather_id == 771:
    return "💨"
elif weather_id == 781:
    return "🌪️"
elif weather_id == 800:
    return "☀️"
elif 801 <= weather_id <= 804:
    return "☁️"
else:
    return ""



if __name__ == '__main__':
app = QApplication(sys.argv)
weather_app = WeatherApp()
weather_app.show()
sys.exit(app.exec_())
"""

class CustomString:
    def __init__(self, text):
        self.text = text

    def angry(self):
        if "." in self.text[-1]:
            print(self.text.upper().replace(".", "!"))
        elif "!" in self.text[-1]:
            print(self.text.upper().replace("!", "!"))
        else:
            print(self.text.upper() + "!")

        return

    def reduce(self):
        result = ""

        for character in self.text:
            if character not in "AEIOUaeiou":
                result += character
        print(result.lower())

        return

    def expand(self):
        spaces = ""

        for x, char in enumerate(self.text):
            if char[0::3].isalpha() and x % 3 == 2:
                spaces += char + " "
            else:
                spaces += char
        print(spaces)

    def acronym(self):
        acronym = ""
        char = self.text.split()

        for first_char in char:
            acronym += first_char[0].upper() + "."
        print(acronym)

        return

is_running = True

while is_running:
    try:
        option = int(input("""Enter option: 
            (1 - angry)
            (2 - reduce)
            (3 - expand)
            (4 - acronym)
            (5 - exit)
Option: """))
        if option == 5:
            is_running = False
            continue

        message = CustomString(text=str(input("Enter text: ")))


        if option == 1:
            message.angry()
        elif option == 2:
            message.reduce()
        elif option == 3:
            message.expand()
        elif option == 4:
           message.acronym()
        else:
            print("Invalid")


    except ValueError:
        print("Invalid")



