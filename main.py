from tkinter import *
from tkinter import filedialog
from mutagen.mp3 import MP3
import pygame
import os
import math

root = Tk()
root.title("Music Player")
root.geometry("500x350")

pygame.mixer.init()

menubar = Menu(root)
root.config(menu=menubar)

songs = []
currentSong = ""
paused = True
loop = IntVar()
songLength = 0

editingTime = False
currentTime = 0
oldTime = 0

def loadMusic():
    global currentSong
    root.directory = filedialog.askdirectory()

    for song in os.listdir(root.directory):
        name,ext = os.path.splitext(song)
        if ext == ".mp3":
            songs.append(song)

    for song in songs:
        songlist.insert("end", song)

    songlist.selection_set(0)
    currentSong = songs[songlist.curselection()[0]]
    pygame.mixer.music.load(os.path.join(root.directory, currentSong))
    pygame.mixer.music.play()
    pygame.mixer.music.pause()

def playMusic():
    global currentSong, paused, songLength

    if not currentSong == "":
        if not paused:
            pygame.mixer.music.play()
        else:
            pygame.mixer.music.unpause()
            paused = False
        songLength = (MP3(os.path.join(root.directory, currentSong)).info.length)

def pauseMusic():
    global paused
    paused = True
    pygame.mixer.music.pause()

def nextMusic():
    global currentSong, paused, currentTime

    try:
        currentTime = 0
        songlist.selection_clear(0, END)
        songlist.selection_set(songs.index(currentSong)+1)
        currentSong = songs[songlist.curselection()[0]]
        pygame.mixer.music.load(os.path.join(root.directory, currentSong))
        playMusic()
    except:
        if loop.get() == 1:
            songlist.selection_clear(0, END)
            songlist.selection_set(0)
            currentSong = songs[songlist.curselection()[0]]
            pygame.mixer.music.load(os.path.join(root.directory, currentSong))
            playMusic()
        pass

def prevMusic():
    global currentSong, paused, currentTime

    try:
        currentTime = 0
        songlist.selection_clear(0, END)
        songlist.selection_set(songs.index(currentSong)-1)
        currentSong = songs[songlist.curselection()[0]]
        pygame.mixer.music.load(os.path.join(root.directory, currentSong))
        playMusic()
    except:
        songlist.selection_clear(0, END)
        songlist.selection_set(0)
        currentSong = songs[songlist.curselection()[0]]
        pygame.mixer.music.load(os.path.join(root.directory, currentSong))
        playMusic()
        pass

def startTimeEdit(val):
    global editingTime

    editingTime = True

def stopTimeEdit(val):
    global editingTime, currentTime

    try:
        pygame.mixer.music.set_pos(float(timeScale.get())/100*songLength)
        currentTime = float(timeScale.get())/100*songLength*1000
        editingTime = False
    except:
        pass

organiseMenu = Menu(menubar, tearoff=False)
organiseMenu.add_command(label="Select Folder", command=loadMusic)
menubar.add_cascade(label="Organise", menu=organiseMenu)

songlist = Listbox(root, bg="black", fg="white", width=100, height=15)
songlist.pack()

playBtnImage = PhotoImage(file="play.png")
pauseBtnImage = PhotoImage(file="pause.png")
nextBtnImage = PhotoImage(file="next.png")
prevBtnImage = PhotoImage(file="previous.png")

timeFrame = Frame(root)
timeFrame.pack()
controlFrame = Frame(root)
controlFrame.pack()

playBtn = Button(controlFrame, image=playBtnImage, borderwidth=0, command=playMusic)
pauseBtn = Button(controlFrame, image=pauseBtnImage, borderwidth=0, command=pauseMusic)
nextBtn = Button(controlFrame, image=nextBtnImage, borderwidth=0, command=nextMusic)
prevBtn = Button(controlFrame, image=prevBtnImage, borderwidth=0, command=prevMusic)

volScale = Scale(controlFrame, from_=0, to=100, orient=HORIZONTAL, length= 200)

timeScale = Scale(timeFrame, from_=0, to=100, orient=HORIZONTAL, length= 400, showvalue= False, resolution=0.1, sliderlength=15)
timeCurrentLabel = Label(timeFrame, text="00:00")
timeMaxLabel = Label(timeFrame, text="00:00")

loopToggle = Checkbutton(controlFrame, text="Loop", variable=loop)

loopToggle.grid(row=1, column=5, padx=7, pady=10)

timeScale.grid(row=0, column=1)
timeScale.bind("<ButtonPress-1>", startTimeEdit)
timeScale.bind("<ButtonRelease-1>", stopTimeEdit)

timeCurrentLabel.grid(row=0, column=0)
timeMaxLabel.grid(row=0, column=2)

volScale.set(50)
volScale.grid(row=1, column=4, padx=7, pady=10)

playBtn.grid(row=1, column=1, padx=7, pady=10)
pauseBtn.grid(row=1, column=2, padx=7, pady=10)
nextBtn.grid(row=1, column=3, padx=7, pady=10)
prevBtn.grid(row=1, column=0, padx=7, pady=10)

def main():
    global currentTime, oldTime

    currentTime += pygame.mixer.music.get_pos()- oldTime
    if(currentTime < 0):
        currentTime = 0
    oldTime = pygame.mixer.music.get_pos()

    if not paused and not pygame.mixer.music.get_busy():
        nextMusic()

    if pygame.mixer.music.get_busy() and not editingTime:
        temp = ""

        if(math.floor(songLength/60)<10):
            temp+="0"+str(math.floor(songLength/60))
        else:
            temp+=str(math.floor(songLength/60))

        if round(songLength-math.floor(songLength/60)*60) < 10:
            temp+=":0"+str(round(songLength-math.floor(songLength/60)*60))
        else:
            temp+=":"+str(round(songLength-math.floor(songLength/60)*60))

        timeMaxLabel.config(text=temp)

        temp = ""
        currentSeconds = currentTime/1000

        if(math.floor(currentSeconds/60)<10):
            temp+="0"+str(math.floor(currentSeconds/60))
        else:
            temp+=str(math.floor(currentSeconds/60))

        if round(currentSeconds-math.floor(currentSeconds/60)*60) < 10:
            temp+=":0"+str(round(currentSeconds-math.floor(currentSeconds/60)*60))
        else:
            temp+=":"+str(round(currentSeconds-math.floor(currentSeconds/60)*60))

        timeCurrentLabel.config(text=temp)

        timeScale.set(currentTime/1000/songLength*100)
    
    pygame.mixer.music.set_volume(volScale.get()/100)
    root.after(1, main)

root.after(1, main)
root.mainloop()