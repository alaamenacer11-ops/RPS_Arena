import cv2
import numpy as np
from config import BOX, COLORS
import os

# Adapted from: https://pyimagesearch.com/2016/03/07/transparent-overlays-with-opencv/
def dark_box(frame, x1, y1, x2, y2):
    """Draw a see-through dark box(used as background for texts)"""
    overlay=frame.copy() #make a copy of the frame
    alpha=0.6 #alpha is the rectangle visibility(0-1)
    cv2.rectangle(overlay,(x1, y1),(x2, y2),(0, 0, 0),-1) #makes a filled rectangle between (x1,y1) and (x2,y2)
    cv2.addWeighted(overlay,alpha,frame,1-alpha,0,frame) #make the rectangle visible

# Adapted from: https://gist.github.com/8938a5d4a47976c745407fe2788c813a
def center_text(frame, text, y, scale, color):
    """Write text in center"""
    font=cv2.FONT_HERSHEY_SIMPLEX #choose the font
    size=cv2.getTextSize(text, font, scale, 2)[0] #how big the text will be (width,height)
    x=(frame.shape[1]-size[0])//2 #the empty distance from right and left of the word
    cv2.putText(frame,text,(x,y),font,scale,color,2,cv2.LINE_AA) #puts the text in the middle

# Adapted from: https://www.geeksforgeeks.org/python/set-countdown-timer-to-capture-image-using-python-opencv/
def draw_countdown(frame, n):
    """Writes number n in the middle of the frame"""
    dark_box(frame,290,180,350,300) #make a background for the number in the center
    center_text(frame,str(n),270,3,COLORS["text"]) #print the number in the center on that background

def draw_round_info(frame, round_no, player_score, ai_score):
    """Show the round number and scores at the top"""
    dark_box(frame,0,0,640,50) #create a background on top
    text=f"Round:{round_no}, player score:{player_score}, ai score:{ai_score}" #preparing the text to display
    cv2.putText(frame,text,(15, 35),cv2.FONT_HERSHEY_SIMPLEX,0.8,COLORS["text"], 2,cv2.LINE_AA) #displays the text on top

def draw_box(frame):
    """Draw the hand position frame"""
    cv2.rectangle(frame,(BOX[0],BOX[1]),(BOX[2],BOX[3]),COLORS["text"],2) #adds the frame of the hand placement

ICON_CACHE = {}


# Emoji graphics: Twemoji, https://github.com/twitter/twemoji (CC-BY 4.0)
def load_icon(move, size):
    """Load assets/<move>.png once and resize it (None if missing)"""
    if (move, size) not in ICON_CACHE:
        picture = cv2.imread(os.path.join("assets", move + ".png"),
                             cv2.IMREAD_UNCHANGED) #keeps the transparent part
        if picture is not None:
            picture = cv2.resize(picture, (size * 2, size * 2))
        ICON_CACHE[(move, size)] = picture
    return ICON_CACHE[(move, size)]


def draw_icon(frame, move, cx, cy, size, color):
    """Paste the emoji of the move; draw shapes if the file is missing"""
    picture = load_icon(move, size)
    if picture is None:
        if move == "rock":
            cv2.circle(frame, (cx, cy), size, color, -1)
        elif move == "paper":
            cv2.rectangle(frame, (cx-size+4, cy-size), (cx+size-4, cy+size), color, 2)
        else:
            cv2.line(frame, (cx-size, cy-size), (cx+size, cy+size), color, 4)
            cv2.line(frame, (cx-size, cy+size), (cx+size, cy-size), color, 4)
        return
    area = frame[cy-size:cy+size, cx-size:cx+size]
    if picture.shape[2] == 4:
        alpha = picture[:, :, 3:4] / 255.0 #0 = see-through, 1 = solid
        area[:] = (picture[:, :, :3] * alpha + area * (1 - alpha)).astype("uint8")
    else:
        area[:] = picture

# Ring colours: the round winner gets green, the loser red, a draw yellow
RING = {"win": COLORS["win"], "lose": COLORS["lose"], "draw": COLORS["draw"]}


def draw_move_row(frame, label, move, y, ring_color, detail, confidence):
    """One row of the move card: label, big emoji (with a ring) and the move name"""
    cv2.putText(frame,label,(20,y-50),cv2.FONT_HERSHEY_SIMPLEX,0.55,COLORS["draw"],2,cv2.LINE_AA) #small title
    draw_icon(frame,move,62,y,32,COLORS["text"]) #big emoji
    if ring_color is not None:
        cv2.circle(frame,(62,y),42,ring_color,3,cv2.LINE_AA) #ring shows who won the round
    cv2.putText(frame,move.capitalize(),(115,y-5),cv2.FONT_HERSHEY_SIMPLEX,0.8,COLORS["text"],2,cv2.LINE_AA)
    if detail is None:
        return
    if confidence is None:
        cv2.putText(frame,"(key)",(115,y+25),cv2.FONT_HERSHEY_SIMPLEX,0.55,COLORS["text"],1,cv2.LINE_AA)
    else:
        if confidence>=0.8:
            bar_color=COLORS["win"] #green when the model is sure
        else:
            bar_color=COLORS["draw"] #yellow when it is less sure
        cv2.rectangle(frame,(115,y+8),(215,y+18),COLORS["text"],1) #empty bar outline
        cv2.rectangle(frame,(115,y+8),(115+int(100*confidence),y+18),bar_color,-1) #filled part
        cv2.putText(frame,f"{int(confidence*100)}%",(115,y+38),cv2.FONT_HERSHEY_SIMPLEX,0.5,COLORS["text"],1,cv2.LINE_AA)


def draw_moves(frame, player_move, confidence, ai_move, result=None):
    """Show a VS card: the player's emoji on top, the ai's emoji under it.
    result ("win"/"lose"/"draw", from the player's side) colours the rings."""
    dark_box(frame,10,110,230,400)
    if result in RING:
        player_ring=RING[result]
        if result=="win":
            ai_ring=RING["lose"]
        elif result=="lose":
            ai_ring=RING["win"]
        else:
            ai_ring=RING["draw"]
    else:
        player_ring=None
        ai_ring=None

    draw_move_row(frame,"YOU",player_move,185,player_ring,True,confidence)

    cv2.line(frame,(20,258),(90,258),COLORS["text"],1,cv2.LINE_AA) #divider with VS in the middle
    cv2.line(frame,(150,258),(220,258),COLORS["text"],1,cv2.LINE_AA)
    cv2.putText(frame,"VS",(102,265),cv2.FONT_HERSHEY_SIMPLEX,0.6,COLORS["text"],2,cv2.LINE_AA)

    draw_move_row(frame,"AI",ai_move,340,ai_ring,None,None)

def right_text(frame, text, x_right, y, scale, color):
    """Write text so that it ends at x_right"""
    font=cv2.FONT_HERSHEY_SIMPLEX
    width=cv2.getTextSize(text, font, scale, 2)[0][0]
    cv2.putText(frame,text,(x_right-width,y),font,scale,color,2,cv2.LINE_AA)


# Side-by-side layout adapted from dipesg's "Rock Paper Scissors" game:
# https://dipesg.github.io/All-AI/computer%20vision%20games/computer%20vision%20projects/2022/07/20/rock.html
# Kept from the source: AI move on the LEFT, player on the RIGHT, each side's score shown with it.
# Changed by us: one see-through banner over the live camera (instead of a background image),
# Twemoji icons, rings coloured by the round result, VS in the middle, confidence or (key).
def draw_side(frame, label, move, score, cx, ring_color, text_left, note):
    """One side of the banner: emoji with ring, then the label, move name and score"""
    draw_icon(frame,move,cx,412,28,COLORS["text"])
    if ring_color is not None:
        cv2.circle(frame,(cx,412),36,ring_color,3,cv2.LINE_AA)
    header=f"{label}  {score}" #label and the side's score, like the source
    if text_left:
        x=cx+50
        cv2.putText(frame,header,(x,396),cv2.FONT_HERSHEY_SIMPLEX,0.5,COLORS["draw"],2,cv2.LINE_AA)
        cv2.putText(frame,move.capitalize(),(x,425),cv2.FONT_HERSHEY_SIMPLEX,0.8,COLORS["text"],2,cv2.LINE_AA)
        if note:
            cv2.putText(frame,note,(x,444),cv2.FONT_HERSHEY_SIMPLEX,0.5,COLORS["text"],1,cv2.LINE_AA)
    else:
        x=cx-50
        right_text(frame,header,x,396,0.5,COLORS["draw"])
        right_text(frame,move.capitalize(),x,425,0.8,COLORS["text"])
        if note:
            font=cv2.FONT_HERSHEY_SIMPLEX
            width=cv2.getTextSize(note,font,0.5,1)[0][0]
            cv2.putText(frame,note,(x-width,444),font,0.5,COLORS["text"],1,cv2.LINE_AA)


def draw_moves_banner(frame, player_move, confidence, ai_move, result=None, player_score=0, ai_score=0):
    """Versus banner along the bottom: AI on the left, VS in the middle, player on the right"""
    dark_box(frame,0,372,640,452)
    if result=="win":
        player_ring=RING["win"]
        ai_ring=RING["lose"]
    elif result=="lose":
        player_ring=RING["lose"]
        ai_ring=RING["win"]
    elif result=="draw":
        player_ring=RING["draw"]
        ai_ring=RING["draw"]
    else:
        player_ring=None
        ai_ring=None

    if confidence is None:
        note="(key)"
    else:
        note=f"{int(confidence*100)}%"

    draw_side(frame,"AI",ai_move,ai_score,50,ai_ring,True,None) #left side
    center_text(frame,"VS",425,1.2,COLORS["text"]) #middle
    draw_side(frame,"YOU",player_move,player_score,590,player_ring,False,note) #right side


def draw_result(frame, result):
    """Show the round result in its colour"""
    dark_box(frame,0,55,640,95)
    if result=="win":
        message="You win!"
    elif result=="lose":
        message="You lose!"
    else:
        message="Draw!"
    center_text(frame,message,85,1,COLORS[result]) #displays the result


def draw_menu(frame, options, selected):
    """Show the menu and colors the selected option"""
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
    """Show top 5 scores"""
    dark_box(frame,100,80,540,440)
    center_text(frame,"Leaderboard",130,1.2,COLORS["text"])
    for i in range(len(scores)):
        name,score=scores[i]
        member=f"{i+1}. {name} - {score}"
        y=190+i*50
        center_text(frame,member,y,0.9,COLORS["text"])


def draw_game_over(frame, winner, stats):
    """Show the winner and the player's stats"""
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
    draw_moves(frame, "rock", 0.93, "paper", "lose")
    draw_result(frame, "draw")
    draw_menu(frame, ["Play", "Leaderboard", "Quit"], 0)
    draw_leaderboard(frame, [("Sara", 5), ("Ali", 4), ("Omar", 3), ("Lina", 2), ("Adam", 1)])"""
    draw_round_info(frame, 5, 3, 2)
    draw_game_over(frame, "player", {"rock": 60, "paper": 20, "scissors": 20, "habit": "You threw rock 60% of the time"})
    cv2.imshow("test", frame)
    cv2.waitKey(0)