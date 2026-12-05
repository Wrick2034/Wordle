import numpy as np
import os
from tqdm import tqdm



def load_words(filename : str) -> list[str]:
    with open(filename,"r",encoding="utf-8") as f:
        return [line.strip().lower() for line in f if len(line.strip()) == 5]




'''Using this function to convert each guess to a pattern like 
    00001 or 01021 etc. with : 
    (0 : Grey, 1: Yellow, 2: Green)
    and then converting the pattern to a number between 0-242 because 3⁵ = 243
'''
def get_pattern(guess: str,answer: str) -> int:
    pattern = [0]*5
    answer_chars = list(answer)

    for i in range(5):
        if guess[i] == answer[i]:
            pattern[i] = 2
            answer_chars[i] = None

    for i in range(5):
        if pattern[i] != 2 and guess[i] in answer_chars:
            pattern[i] = 1
            answer_chars[answer_chars.index(guess[i])] = None

    # print(pattern)

    return sum(val*(3**i) for i,val in enumerate(pattern))




def get_or_build_matrix(guesses: list[str],answers: list[str],cache: str = "patterns.npy") -> np.ndarray:

    # If matrix already there
    if os.path.exists(cache):
        matrix = np.load(cache)
        if matrix.shape == (len(guesses),len(answers)):
            print("Loaded cache pattern matrix")
            return matrix

    matrix = np.zeros((len(guesses),len(answers)),dtype=np.uint8)
    for i,guess in tqdm(enumerate(guesses),total = len(guesses), desc = "Building Matrix"):
        for j,answer in enumerate(answers):
            matrix[i,j] = get_pattern(guess,answer)

    np.save(cache,matrix)
    print(f"Saved cache pattern matrix in : {cache}")
    return matrix





def get_top_picks(possible_ans_indices: np.ndarray, matrix : np.ndarray, guesses: list[str], answers : list[str], top_n : int = 5):

    num_possible = len(possible_ans_indices)

    if num_possible <= 1:
        return [(answers[possible_ans_indices[0]],0.0,1.0)] if num_possible == 1 else []

    scores = []

    # Map remaining possible answer words to a set for fast p(word) lookup
    possible_answer_words = {answers[idx] for idx in possible_ans_indices}

    sub_matrix = matrix[:,possible_ans_indices]

    for guess_idx,guess_word in enumerate(guesses):
        counts = np.bincount(sub_matrix[guess_idx],minlength = 243)
        probs = counts[counts>0]/num_possible
        entropy = -np.sum(probs * np.log2(probs))
        p_word = (1.0/num_possible) if guess_word in possible_answer_words else 0.0

        scores.append((guess_word,entropy,p_word))

    # Sort by highest E[Info.] first, then break ties by p(word)
    scores.sort(key=lambda x: (x[1], x[2]), reverse=True)
    return scores[:top_n]


def parse_feedback_input(fb_str: str) -> int:
    return sum(int(ch) * (3 ** i) for i, ch in enumerate(fb_str.strip()))
