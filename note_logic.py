def is_black_key(pitch):
    #нота - диез?
    return (pitch % 12) in (1, 3, 6, 8, 10)

def note_name(pitch):
    """'C4', 'D#5' и т.д."""
    names = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
    return f"{names[pitch % 12]}{pitch // 12 - 1}"