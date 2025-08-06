# X-bank

X Bank is a simple command line bank simulator, with an enhanced terminal, where user can create an account, manage their money, take load, transfer money and go to the casino.

Functionalities : 
account creation using a JSON to store the users. Hashing of passwords. Admin and classic user role. Show balance, trasnfer, casino and many more !

If you are using a mac, you're all set! if you're using a windows device, you nedd to remove all the getch.getch() and replace them with msvcrt.getch()


Requirements : 
#import msvcrt # for windows
import getch # for mac
import os
import random
import hashlib
import json
import time
import sys
import threading
from colorama import Fore, Style, init
