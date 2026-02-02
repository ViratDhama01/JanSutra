print("Importing ctk...")
import customtkinter as ctk
print("Importing PIL...")
from PIL import Image, ImageTk
print("Importing playwright...")
from playwright.async_api import async_playwright
print("Importing local modules...")
import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), 'src/python')))
from data_manager import DataManager
print("Imports success!")
