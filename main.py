#import msvcrt # for windows
import getch # for mac
import os
import random
import hashlib
import json
import time
import sys
import threading
import plotext as plt
from colorama import Fore, Style, init
from datetime import datetime, timedelta







init(autoreset=True)  # Ensures color reset after each output


class User:
    def __init__(self, name, surname, password, age, user_id, permissions=1, balance=0, wallet=None, trust=100, loans=None, can_delete=True, code=None,transaction_history=None):
        self.name = name
        self.surname = surname
        self.password = password
        self.age = age
        self.user_id = user_id
        self.permissions = permissions  # 1 for user, 0 for admin
        self.balance = balance
        self.wallet = wallet or {}
        self.loans = loans or {}
        self.can_delete = can_delete
        self.code = code
        self.trust = trust
        self.transaction_history = transaction_history or []

    def check_delete(self):
        return self.balance == 0 and not self.wallet

    def log_transaction(self, description, amount):
        self.transaction_history.append({"description": description, "amount": amount})

    def to_dict(self):
        return vars(self) # convert the User object to a dictionary

    @staticmethod 
    def from_dict(data):
        return User(**data) # **data unpacks the dictionary into keyword arguments for the User constructor


class Bank:
    def __init__(self, name="X Bank"):
        self.name = name
        self.users = []
        self.load_users()
        self.current_user = None
        self.loan_threads = {} 

    def load_users(self):
        if os.path.exists("files/credentials.json"):
            with open("files/credentials.json", "r") as file:
                users_data = json.load(file)
                self.users = [User.from_dict(user) for user in users_data]
        else:
            self.users = []

    def save_users(self):
        with open("files/credentials.json", "w") as file:
            json.dump([user.to_dict() for user in self.users], file, indent=4) # save users as a list of dictionaries

    def clear_screen(self):
        os.system("cls" if os.name == "nt" else "clear") #nt for Windows, clear for the other systems

    def fake_loading_bar(self, text="Loading"):
        print(Fore.LIGHTBLUE_EX + text, end="")
        for i in range(10):
            print("#", end="", flush=True)
            time.sleep(0.1)
        print()

    def display_logo(self):
        self.clear_screen()
        logo = f"""
        {Fore.LIGHTBLUE_EX}██╗  ██╗    ██████╗  █████╗ ███╗   ██╗██╗  ██╗
        ╚██╗██╔╝    ██╔══██╗██╔══██╗████╗  ██║██║ ██╔╝
         ╚███╔╝     ██████╔╝███████║██╔██╗ ██║█████╔╝
         ██╔██╗     ██╔══██╗██╔══██║██║╚██╗██║██╔═██╗
        ██╔╝ ██╗    ██████╔╝██║  ██║██║ ╚████║██║  ██╗
        ╚═╝  ╚═╝    ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═══╝╚═╝  ╚═╝

        Welcome to {self.name}!{Style.RESET_ALL}
        """
        print(logo)
        print(Fore.LIGHTBLUE_EX + "-" * 60)

    def main_menu(self):
        while True:
            self.display_logo()
            print(Fore.LIGHTBLUE_EX + "1. Open an account")
            print(Fore.LIGHTBLUE_EX + "2. Log in")
            print(Fore.LIGHTBLUE_EX + "3. Exit")
            print(Fore.LIGHTBLUE_EX + "-" * 60)
            choice = input(Fore.LIGHTBLUE_EX + "Choose an option: ")
            self.clear_screen()
            if choice == "1":
                self.create_user()
            elif choice == "2":
                self.login()
            elif choice == "3":
                print(Fore.LIGHTBLUE_EX + "Thank you for visiting X Bank!")
                break#
            else:
                print(Fore.LIGHTBLUE_EX + "Invalid option, try again.")

    def create_user(self):
        self.display_logo()
        print(Fore.LIGHTBLUE_EX + "Creation a new account.")
        name = input(Fore.LIGHTBLUE_EX + "Enter your last name: ")
        surname = input(Fore.LIGHTBLUE_EX + "Enter your first name: ")
        while True:
            pwd = input(Fore.LIGHTBLUE_EX + "Enter a password (6 numbers): ")
            if len(pwd) == 6 and pwd.isdigit():
                break
            print(Fore.LIGHTBLUE_EX + "Invalid password! Try again.")
        conf_pwd = input(Fore.LIGHTBLUE_EX + "Confirm your password : ")
        while pwd != conf_pwd:
            print(Fore.LIGHTBLUE_EX + "Passwords don't match!")
            conf_pwd = input(Fore.LIGHTBLUE_EX + "Confirm your password: ")
        age = int(input(Fore.LIGHTBLUE_EX + "Enter your age: "))
        if 13 <= age <= 123:
            user_id = name[0] + str(random.randint(1000, 9999)) + surname[-1]
            code = random.randint(1000, 9999)
            hashed_pwd = hashlib.md5(pwd.encode()).hexdigest()
            permissions = 0 if name.lower() == "admin" else 1
            new_user = User(name, surname, hashed_pwd, age, user_id, permissions, code=code)
            self.users.append(new_user)
            self.save_users()
            print(Fore.LIGHTBLUE_EX + f"Account successfully created! Your ID: {user_id}")
            self.fake_loading_bar("Finalisation")
        else:
            print(Fore.LIGHTBLUE_EX + "Invalid age! You should be between 13 and 123 years old to open an account.")
        #msvcrt.getch()
        getch.getch()


    def login(self):
        self.display_logo()
        print(Fore.LIGHTBLUE_EX + "Connection.")
        name = input(Fore.LIGHTBLUE_EX + "Enter your last name: ")
        surname = input(Fore.LIGHTBLUE_EX + "Enter your first name: ")
        pwd = input(Fore.LIGHTBLUE_EX + "Enter your password : ")
        hashed_pwd = hashlib.md5(pwd.encode()).hexdigest()
        for user in self.users:
            if user.name == name and user.surname == surname and user.password == hashed_pwd:
                self.current_user = user
                self.fake_loading_bar("Connection in process")
                if self.current_user.permissions == 0:
                    self.admin_dashboard()
                else:
                    self.user_dashboard()
                return
        print(Fore.LIGHTBLUE_EX + "Incorrect information !")
        #msvcrt.getch()
        getch.getch()


    def admin_dashboard(self):
        while True:
            self.display_logo()
            print(Fore.LIGHTBLUE_EX + f"Welcome back Admin {self.current_user.name}!")
            print(Fore.LIGHTBLUE_EX + "1. Delete an account")
            print(Fore.LIGHTBLUE_EX + "2. Modify user balance")
            print(Fore.LIGHTBLUE_EX + "3. View transactions")
            print(Fore.LIGHTBLUE_EX + "4. Exit")
            choice = input(Fore.LIGHTBLUE_EX + "Choose an option: ")
            self.clear_screen()
            if choice == "1":
                self.delete_account()
            elif choice == "2":
                self.modify_balance()
            elif choice == "3":
                self.view_transactions()
            elif choice == "4":
                self.current_user = None
                break
            else:
                print(Fore.LIGHTBLUE_EX + "Invalid option.")

    def delete_account(self):
        user_id = input(Fore.LIGHTBLUE_EX + "Enter user ID to delete: ")
        for user in self.users:
            if user.user_id == user_id:
                if user.permissions == 0:
                    print(Fore.LIGHTBLUE_EX + "Impossible to delete an admin!")
                    return
                self.users.remove(user)
                self.save_users()
                print(Fore.LIGHTBLUE_EX + f"User {user_id} has been deleted.")
                return
        print(Fore.LIGHTBLUE_EX + "User {user_id} not found.")

    def modify_balance(self):
        user_id = input(Fore.LIGHTBLUE_EX + "Enter user ID: ")
        for user in self.users:
            if user.user_id == user_id:
                amount = float(input(Fore.LIGHTBLUE_EX + "Enter new balance: "))
                user.balance = amount
                self.save_users()
                print(Fore.LIGHTBLUE_EX + f"User {user_id}'s balance was updated.")
                return
        print(Fore.LIGHTBLUE_EX + "User not found.")

    def view_transactions(self):
          # Module to detect key press (Windows only)

        if self.current_user is None:
            print(Fore.LIGHTRED_EX + "There are no users...")
            return

        print(Fore.LIGHTBLUE_EX + "History of transactions:")
        if not self.current_user.transaction_history:
            print(Fore.LIGHTBLUE_EX + "No transaction found.")
        else:
            for transaction in self.current_user.transaction_history:
                print(Fore.LIGHTBLUE_EX + f"{transaction['description']}: {transaction['amount']}")

        print(Fore.LIGHTBLUE_EX + "Press a key to continue...")
        #msvcrt.getch()
        getch.getch()


    def user_dashboard(self):
        while True:
            self.display_logo()
            print(Fore.LIGHTBLUE_EX + f"Welcome, {self.current_user.name}!")
            print(Fore.LIGHTBLUE_EX + "1. Take a loan")
            print(Fore.LIGHTBLUE_EX + "2. View transaction history")
            print(Fore.LIGHTBLUE_EX + "3. Transfer money")
            print(Fore.LIGHTBLUE_EX + "4. Show balance")
            print(Fore.LIGHTBLUE_EX + "5. Casino")
            print(Fore.LIGHTBLUE_EX + "6. Exit")
            choice = input(Fore.LIGHTBLUE_EX + "Choose an option: ")
            self.clear_screen()
            if choice == "1":
                self.take_loan()
            elif choice == "2":
                self.view_transactions()
            elif choice == "3":
                self.transfer_funds()
            elif choice == "4":
                self.show_balance()
            elif choice == "5":
                if self.current_user.age < 18:
                    print(Fore.LIGHTBLUE_EX + "Sorry, you must be at least 18 years old to go to the casino.")
                else:
                    self.casino()
            elif choice == "6":
                print(Fore.LIGHTBLUE_EX + "Deconnecting.")
                self.current_user = None
                break
            else:
                print(Fore.LIGHTBLUE_EX + "Invalid option.")

    def show_balance(self):
        print(Fore.LIGHTBLUE_EX + f"Your balance : {self.current_user.balance} euros.")
        print(Fore.LIGHTBLUE_EX + f"Press a key to continue...")
        #msvcrt.getch()
        getch.getch()

    def transfer_funds(self):
        print(Fore.LIGHTBLUE_EX + "Transfer money:")

        # Collecte des informations de l'utilisateur
        sender_name = input(Fore.LIGHTBLUE_EX + "Your first name: ")
        sender_surname = input(Fore.LIGHTBLUE_EX + "Your last name : ")
        receiver_name = input(Fore.LIGHTBLUE_EX + "First name of the receiver: ")
        receiver_surname = input(Fore.LIGHTBLUE_EX + "Last name of the receiver: ")
        amount = float(input(Fore.LIGHTBLUE_EX + "Amount to transfer : "))

        # Recherche des utilisateurs
        sender = self.find_user_by_name(sender_name, sender_surname)
        receiver = self.find_user_by_name(receiver_name, receiver_surname)

        # Vérification de la validité des utilisateurs
        if not sender or not receiver:
            print(Fore.RED + "Invalid information.")
            print(Fore.LIGHTBLUE_EX + f"Press a key to continue...")
            #msvcrt.getch()
            getch.getch()
            return

        # Vérification des fonds disponibles
        if sender.balance < amount:
            print(Fore.RED + "Not enough money.")
            print(Fore.LIGHTBLUE_EX + f"Press a key to continue...")
            #msvcrt.getch()
            getch.getch()

            return

        # Réalisation du transfert
        sender.balance -= amount
        receiver.balance += amount

        # Enregistrement des transactions
        sender.log_transaction(f"Transfer to {receiver.name} {receiver.surname}", -amount)
        receiver.log_transaction(f"Transfer from {sender.name} {sender.surname}", amount)

        # Sauvegarde des données
        self.save_users()

        # Confirmation du transfert
        print(Fore.GREEN + f"Successfull transfer! {amount} euros transferred from {sender.name} to {receiver.name}.")
        #msvcrt.getch()
        getch.getch()

    def find_user_by_name(self, name, surname):
        for user in self.users:
            if user.name == name and user.surname == surname:
                return user
        return None

    def start_loan_repayment_thread(self, user):
        def repay_loan():
            while True:
                time.sleep(300)  # simulate one month in 300 seconds for demonstration
                with threading.Lock():  # to secure access to user data
                    if user.loans.get("Prêt", 0) <= 0:
                        print(Fore.LIGHTBLUE_EX + "The loan is fully repaid.")
                        user.loans.pop("Prêt", None)
                        self.loan_threads.pop(user.user_id, None)  # Remove thread reference
                        break
                    elif user.balance >= user.loans["mensualite"]:
                        user.balance -= user.loans["mensualite"]
                        user.loans["Prêt"] -= user.loans["mensualite"]
                        user.log_transaction("Automatic monthly repayment", -user.loans["mensualite"])
                        self.save_users()
                        print(Fore.LIGHTBLUE_EX +
                              f"Repayment of {user.loans['mensualite']} done. Yet to be paid : {user.loans['Prêt']:.2f}")
                    else:
                        print(Fore.LIGHTBLUE_EX +
                              "Not enough money to start the repayment process. Deposit required.")
                        break

        # Start the repayment thread if not already running
        if user.user_id not in self.loan_threads:
            loan_thread = threading.Thread(target=repay_loan, daemon=True)
            self.loan_threads[user.user_id] = loan_thread
            loan_thread.start()

    def take_loan(self):
        print(Fore.LIGHTBLUE_EX + "Interview for a bank loan.")
        # Check the user eligibility to get a loan
        print(Fore.LIGHTBLUE_EX + "Please answer a few questions to determine your eligibility.")
        age = self.current_user.age
        if age < 18:
            print(Fore.LIGHTBLUE_EX + "Sorry, you must be at least 18 years old to apply for a loan.")
            print(Fore.LIGHTBLUE_EX + f"Press a key to continue...")
            #msvcrt.getch()
            getch.getch()
            return

        revenu_stable = input(Fore.LIGHTBLUE_EX + "Do you have a stable source of income? (yes/no): ").lower()
        if revenu_stable != "yes":
            print(Fore.LIGHTBLUE_EX + "Sorry, we cannot approve a loan without a stable source of income.")
            print(Fore.LIGHTBLUE_EX + f"Press a key to continue...")
            #msvcrt.getch()
            getch.getch()
            return

        print(Fore.LIGHTBLUE_EX + "Checking your trust score...")
        time.sleep(1)
        if self.current_user.trust < 50:
            print(Fore.LIGHTBLUE_EX + "Your credit score is too low to apply for a loan.")
            return

        # loan details
        print(Fore.LIGHTBLUE_EX + "Congratulations, you are eligible for a loan!")
        montant_pret = float(input(Fore.LIGHTBLUE_EX + "Enter the desired loan amount: "))
        montant_max = self.current_user.trust * 10
        if montant_pret > montant_max:
            print(Fore.LIGHTBLUE_EX + f"Sorry, the maximum amount you can borrow is {montant_max}.")
            print(Fore.LIGHTBLUE_EX + f"Press a key to continue...")
            #msvcrt.getch()
            getch.getch()
            return

        periode_remboursement = int(input(Fore.LIGHTBLUE_EX + "How many months would you like to repay the loan? (max 12): "))
        if periode_remboursement > 12 or periode_remboursement <= 0:
            print(Fore.LIGHTBLUE_EX + "The repayment period must be between 1 and 12 months.")
            print(Fore.LIGHTBLUE_EX + f"Press a key to continue...")
            #msvcrt.getch()
            getch.getch()
            return

        mensualite = round(montant_pret / periode_remboursement, 2)
        print(Fore.LIGHTBLUE_EX + f"Your monthly payment will be {mensualite} for {periode_remboursement} months.")

        # Approbation du prêt
        self.current_user.loans["Prêt"] = montant_pret
        self.current_user.loans["mensualite"] = mensualite
        self.current_user.balance += montant_pret
        self.current_user.log_transaction("Prêt reçu", montant_pret)
        print(Fore.LIGHTBLUE_EX + f"Prêt approuvé! {montant_pret} ont été ajoutés à votre compte.")
        self.save_users()

        # Start the repayment process
        self.start_loan_repayment_thread(self.current_user)
        #msvcrt.getch()
        getch.getch()


    def casino(self):
        print(Fore.LIGHTBLUE_EX + "Are you ready to make some money ? (or lose it all...)")
        print(Fore.LIGHTBLUE_EX + "Choose a game:")
        print(Fore.LIGHTBLUE_EX + "1. Roulette")
        print(Fore.LIGHTBLUE_EX + "2. Blackjack")
        print(Fore.LIGHTBLUE_EX + "3. Exit")
        choice = input(Fore.LIGHTBLUE_EX + "Choose an option: ")
        if choice == "1":
            self.roulette()
        elif choice == "2":
            self.blackjack()
        elif choice == "3":
            return
        else:
            print(Fore.LIGHTRED_EX + "Invalid option, try again.")


    def roulette(self):
        print(Fore.LIGHTBLUE_EX + "Welcome to the Roulette!")
        print(Fore.LIGHTBLUE_EX + "You can bet on a number (0-36) or on red/black.")
        print(Fore.LIGHTBLUE_EX + "If you win on a number, you win 8 times your bet amount, and 2 times on the color.")
        number = input(Fore.LIGHTBLUE_EX + "Enter a number you want to bet on (number): ")
        color_guess = input(Fore.LIGHTBLUE_EX + "Enter your color guess (red/black) or exit: ").lower()
        if color_guess not in ['red', 'black', 'exit']:
            print(Fore.LIGHTRED_EX + "Invalid color choice. Please choose red or black.")
            return
        if color_guess == 'exit':
            print(Fore.LIGHTBLUE_EX + "Exiting the roulette game.")
            return
        if not number.isdigit() or not (0 <= int(number) <= 36):
            print(Fore.LIGHTRED_EX + "Invalid number choice. Please enteer a number between 0 and 36.")
        bet_amount = float(input(Fore.LIGHTBLUE_EX + "Enter your bet amount: "))
        if bet_amount > self.current_user.balance:
            print(Fore.LIGHTRED_EX + "You don't have enough money to place this bet.")
            return
        self.current_user.balance -= bet_amount
        winning_number = random.randint(0, 36)
        color = 'black' if winning_number % 2 == 0 else 'red'   
        print(Fore.LIGHTBLUE_EX + f"The winning number is {winning_number} ({color}).")
        time.sleep(0.1)

        if str(winning_number) == number and color_guess == color:
            winnings = bet_amount * 10
            self.current_user.balance += winnings
            self.current_user.log_transaction("Roulette win", winnings)
            print(Fore.GREEN + f"You win 3 times your bet amount, so {winnings} euros!")
        elif str(winning_number) == number and color_guess != color:
            winnings = bet_amount * 8
            self.current_user.balance += winnings
            self.current_user.log_transaction("Roulette win", winnings)
            print(Fore.GREEN + f"You win 8 times your bet amount, so {winnings} euros!")
        elif color_guess == color and str(winning_number) != number:
            winnings = bet_amount * 2
            self.current_user.balance += winnings
            self.current_user.log_transaction("Roulette win", winnings)
            print(Fore.GREEN + f"You win double your bet amount, so {winnings} euros!")
        getch.getch()
    

    def blackjack(self):
        print(Fore.LIGHTBLUE_EX + "Welcome to Blackjack!")
        print(Fore.LIGHTBLUE_EX + "You will play against the dealer.")
        print(Fore.LIGHTBLUE_EX + "The goal is to get as close to 21 as possible without going over.")
        print(Fore.LIGHTBLUE_EX + "Face cards are worth 10, aces are only worth 11 but can become 1 if the value of the hand is > 21, and other cards are worth their value.")
        bet_amount = float(input(Fore.LIGHTBLUE_EX + "Enter your bet amount: "))
        if bet_amount > self.current_user.balance:
            print(Fore.RED + "You don't have enough money to place this bet.")
            return
        self.current_user.balance -= bet_amount
        print(Fore.LIGHTBLUE_EX + "Dealing cards...")
        time.sleep(0.1)
        player_hand = [random.randint(1, 11), random.randint(1, 11)]
        dealer_hand = [random.randint(1, 11), random.randint(1, 11)]
        
        def calculate_hand_value(hand):
            value = sum(hand)
            if value > 21 and 11 in hand: 
                hand.remove(11)
                hand.append(1)  
                value = sum(hand)
            return value 
        
        while True:
            player_value = calculate_hand_value(player_hand)
            dealer_value = calculate_hand_value(dealer_hand)
            
            print(Fore.LIGHTBLUE_EX + f"Your hand: {player_hand} (value: {player_value})")
            print(Fore.LIGHTBLUE_EX + f"Dealer's visible card: {dealer_hand[0]}")
            time.sleep(0.1)
            if player_value == 21:
                print(Fore.GREEN + "Blackjack! You win!")
                self.current_user.balance += 2.5 * bet_amount
                self.current_user.log_transaction("Blackjack win", 2.5 * bet_amount)
                break
            
            if player_value > 21:
                print(Fore.LIGHTBLUE_EX + f"Your hand: {player_hand} (value: {player_value})")
                print(Fore.RED + "You busted! Dealer wins.")
                break
            
            action = input(Fore.LIGHTBLUE_EX + "Do you want to hit or stand? ").lower()
            if action == 'hit':
                player_hand.append(random.randint(1, 11))
            elif action == 'stand':
                break
            else:
                print(Fore.RED + "Invalid action. Please choose 'hit' or 'stand'.")
        if player_value <= 21:
            print(Fore.LIGHTBLUE_EX + f"Your hand : {player_hand} (value: {player_value})")
            print(Fore.LIGHTBLUE_EX + f"Dealer's hand: {dealer_hand} (value: {dealer_value})")
            while dealer_value < 17:
                    print(Fore.LIGHTBLUE_EX + f"Dealer's hand is less than 17, dealer hits.")
                    dealer_hand.append(random.randint(1, 11))
                    dealer_value = calculate_hand_value(dealer_hand)
                    print(Fore.LIGHTBLUE_EX + f"Dealer's hand: {dealer_hand} (value: {dealer_value})")
                    time.sleep(0.3)

        
        if dealer_value > 21:
            print(Fore.GREEN + "Dealer busted! You win!")
            self.current_user.balance += 2 * bet_amount
            self.current_user.log_transaction("Blackjack win", 2 * bet_amount)
            return
        if player_value > dealer_value:
            print(Fore.GREEN + "You win!")
            self.current_user.balance += 2 * bet_amount
            self.current_user.log_transaction("Blackjack win", 2 * bet_amount)
        elif player_value < dealer_value:
            print(Fore.RED + "Dealer wins!")
            self.current_user.log_transaction("Blackjack loss", -bet_amount)

        else:
            print(Fore.YELLOW + "It's a tie! Your bet is returned.")
            self.current_user.balance += bet_amount
        print(Fore.LIGHTBLUE_EX + f"Your new balance is {self.current_user.balance} euros.")

        getch.getch()
bank = Bank()
bank.main_menu()
