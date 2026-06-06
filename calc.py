import tkinter as tk

calculation = ""

def add_to_calculation(symbol):
    global calculation
    calculation += str(symbol)
    text_result.delete(1.0, "end")
    text_result.insert(1.0, calculation)

def evaluate_calculation():
    global calculation
    try:
        calculation = str(eval(calculation))
        text_result.delete(1.0, "end")
        text_result.insert(1.0, calculation)
    except:
        clear_field()
        text_result.insert(1.0, "Error")

def clear_field():
    global calculation
    calculation = ""
    text_result.delete(1.0, "end")

BG_COLOR = "#E8DFF5"       
TEXT_BOX_BG = "#FFFDF9"    
TEXT_COLOR = "#333333"     
BTN_NUM_BG = "#DDEDEA"  
BTN_OP_BG = "#FCE1E4"     
BTN_EQ_BG = "#FCF6BD"     


RETRO_FONT = ("Courier New", 14, "bold")
DISPLAY_FONT = ("Courier New", 20, "bold")


root = tk.Tk()
root.title("Cute Calc~")
root.geometry("320x350")
root.configure(bg=BG_COLOR)

text_result = tk.Text(root, height=2, width=16, font=DISPLAY_FONT, bg=TEXT_BOX_BG, fg=TEXT_COLOR, bd=4, relief="sunken", highlightthickness=0)
text_result.grid(columnspan=5, padx=15, pady=15)

def create_button(text, command, row, column, bg_color, columnspan=1, width=5):
    btn = tk.Button(
        root, 
        text=text, 
        command=command, 
        width=width, 
        font=RETRO_FONT,
        bg=bg_color, 
        fg=TEXT_COLOR,
        activebackground=BG_COLOR, 
        bd=4,                      
        relief="raised", 
        highlightthickness=0
    )
    btn.grid(row=row, column=column, columnspan=columnspan, padx=3, pady=3)
    return btn



create_button("1", lambda: add_to_calculation(1), 2, 1, BTN_NUM_BG)
create_button("2", lambda: add_to_calculation(2), 2, 2, BTN_NUM_BG)
create_button("3", lambda: add_to_calculation(3), 2, 3, BTN_NUM_BG)

create_button("4", lambda: add_to_calculation(4), 3, 1, BTN_NUM_BG)
create_button("5", lambda: add_to_calculation(5), 3, 2, BTN_NUM_BG)
create_button("6", lambda: add_to_calculation(6), 3, 3, BTN_NUM_BG)

create_button("7", lambda: add_to_calculation(7), 4, 1, BTN_NUM_BG)
create_button("8", lambda: add_to_calculation(8), 4, 2, BTN_NUM_BG)
create_button("9", lambda: add_to_calculation(9), 4, 3, BTN_NUM_BG)

create_button("0", lambda: add_to_calculation(0), 5, 2, BTN_NUM_BG)


create_button("+", lambda: add_to_calculation("+"), 2, 4, BTN_OP_BG)
create_button("-", lambda: add_to_calculation("-"), 3, 4, BTN_OP_BG)
create_button("x", lambda: add_to_calculation("*"), 4, 4, BTN_OP_BG)
create_button("/", lambda: add_to_calculation("/"), 5, 4, BTN_OP_BG)
create_button("(", lambda: add_to_calculation("("), 5, 1, BTN_OP_BG)
create_button(")", lambda: add_to_calculation(")"), 5, 3, BTN_OP_BG)


create_button("C", clear_field, 6, 1, BTN_OP_BG, columnspan=2, width=11)
create_button("=", evaluate_calculation, 6, 3, BTN_EQ_BG, columnspan=2, width=11)

root.mainloop()