import cv2
import numpy as np
from config import BOX, COLORS


# Adapted from: https://pyimagesearch.com/2016/03/07/transparent-overlays-with-opencv/
def dark_box(frame, x1, y1, x2, y2):
    """Draw a see-through dark box."""
    overlay=frame.copy() #make a copy of the frame
    alpha=0.6 #alpha is the rectangle visibility(0-1)
    cv2.rectangle(overlay,(x1, y1),(x2, y2),(0, 0, 0),-1) #makes a filled rectangle between (x1,y1) and (x2,y2)
    cv2.addWeighted(overlay,alpha,frame,1-alpha,0,frame) #make the rectangle visible

# Adapted from: https://gist.github.com/8938a5d4a47976c745407fe2788c813a
def center_text(frame, text, y, scale, color):
    """Write text centred horizontally."""
    font=cv2.FONT_HERSHEY_SIMPLEX #choose the font
    size=cv2.getTextSize(text, font, scale, 2)[0] #how big the text will be (width,height)
    x=(frame.shape[1]-size[0])//2 #the empty distance from right and left of the word
    cv2.putText(frame,text,(x,y),font,scale,color,2,cv2.LINE_AA) #puts the text in the middle

# Adapted from: https://www.geeksforgeeks.org/python/set-countdown-timer-to-capture-image-using-python-opencv/
def draw_countdown(frame, n):
    """Show the countdown number in the middle."""
    dark_box(frame,290,180,350,300) #make a background for the number in the center
    center_text(frame,str(n),270,3,COLORS["text"]) #print the number in the center on that background

def draw_round_info(frame, round_no, player_score, ai_score):
    """Show the round number and scores at the top."""
    dark_box(frame,0,0,640,50) #create a background on top
    text=f"Round:{round_no}, player score:{player_score}, ai score:{ai_score}" #preparing the text to display
    cv2.putText(frame,text,(15, 35),cv2.FONT_HERSHEY_SIMPLEX,0.8,COLORS["text"], 2,cv2.LINE_AA) #displays the text on top

def draw_box(frame):
    """Draw the outline where the player puts their hand."""
    cv2.rectangle(frame,(BOX[0],BOX[1]),(BOX[2],BOX[3]),COLORS["text"],2) #adds the frame of the hand placement


def draw_moves(frame, player_move, confidence, ai_move):
    """Show the player's move, the model's confidence and the AI's move."""
    dark_box(frame,10,110,280,200) #creats a background to display the player and ai moves
    percent=int(confidence*100) #turns the confidence to a percentage
    you=f"YOU: {player_move.capitalize()} {percent}%" #the player move(exemple: YOU:Rock 90%)
    ai=f"AI: {ai_move.capitalize()}" #the ai move(exemple: AI:Paper)
    cv2.putText(frame,you,(20,145),cv2.FONT_HERSHEY_SIMPLEX,0.7,COLORS["text"],2) #displays the player move
    cv2.putText(frame,ai,(20,180),cv2.FONT_HERSHEY_SIMPLEX,0.7,COLORS["text"],2) #displays the ai move


def draw_result(frame, result):
    """Show the round result in its colour."""
    dark_box(frame,0,55,640,95)
    if result=="win":
        message="You win!"
    elif result=="lose":
        message="You lose!"
    else:
        message="Draw!"
    center_text(frame,message,85,1,COLORS[result]) #displays the result


def draw_menu(frame, options, selected):
    """Show the menu and highlight the selected option."""
    dark_box(frame,150,80,490,400) #makes a background for the menu title
    center_text(frame,"RPS Arena",130,1.2,COLORS["text"]) #display the menu title
    for i in range(len(options)):
        if i==selected:
            color=COLORS["draw"]
        else:
            color=COLORS["text"]
        y=200+i*60
        center_text(frame,options[i],y,1,color)


def draw_leaderboard(frame, scores):
    """Show the top 5 scores."""
    dark_box(frame,150,80,490,440)
    center_text(frame,"Leaderboard",130,1.2,COLORS["text"])
    for i in range(len(scores)):
        name,score=scores[i]
        member=f"{i+1}. {name} - {score}"
        y=190+i*50
        center_text(frame,member,y,0.9,COLORS["text"])


def draw_game_over(frame, winner, stats):
    """Show the winner and the player's stats."""
    dark_box(frame,40,80,600,420) #background for the game over page
    if winner=="player":
        msg="You won the game!"
        res="win"
    elif winner=="ai":
        msg="The AI won!"
        res="lose"
    else:
        msg="It's a draw!"
        res="draw"
    center_text(frame,msg,140,1.2,COLORS[res]) #displays the winner's msg
    percents=f"Rock: {stats['rock']}%, Paper: {stats['paper']}%, Scissors: {stats['scissors']}%"
    center_text(frame,percents,230,0.7,COLORS["text"]) #displays the game stats
    center_text(frame,stats['habit'],300,0.6,COLORS["text"]) #displays the player's habit during the game

#testing (this wont work unless u run the program from this file directly)
if __name__ == "__main__":
    frame = np.full((480, 640, 3), 180, np.uint8)  #grey test image
    #uncomment by the part u want to test
    """draw_countdown(frame, 3)
    draw_round_info(frame, 2, 1, 0)
    draw_box(frame)
    draw_moves(frame, "rock", 0.93, "paper")
    draw_result(frame, "draw")
    draw_menu(frame, ["Play", "Leaderboard", "Quit"], 0)
    draw_leaderboard(frame, [("Sara", 5), ("Ali", 4), ("Omar", 3), ("Lina", 2), ("Adam", 1)])"""
    draw_round_info(frame, 5, 3, 2)
    draw_game_over(frame, "player", {"rock": 60, "paper": 20, "scissors": 20, "habit": "You threw rock 60% of the time"})
    cv2.imshow("test", frame)
    cv2.waitKey(0)
