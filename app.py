import numpy as np
from backend.utils import load_words,get_or_build_matrix,get_top_picks,parse_feedback_input



if __name__ == "__main__":
    answers = load_words("words/possible_answers.txt")
    guesses = load_words("words/all_guesses.txt")
    
    # Ensure every possible answer is also included in the valid guesses list
    guesses = sorted(list(set(guesses).union(set(answers))))
    guess_to_idx = {word: i for i, word in enumerate(guesses)}
    
    matrix = get_or_build_matrix(guesses, answers)
    possible_ans_indices = np.arange(len(answers))
    
    while len(possible_ans_indices) > 1:
        uncertainty = np.log2(len(possible_ans_indices))
        print(f"\nRemaining possibilities: {len(possible_ans_indices)} ({uncertainty:.2f} Bits)")
        print(f"{'Top Picks':<10} | {'E[Info.]':<10} | {'p(word)'}")
        print("-" * 35)
        
        for word, info, p_word in get_top_picks(possible_ans_indices, matrix, guesses, answers):
            print(f"{word:<10} | {info:<10.2f} | {p_word:.5f}")
            
        guess = input("\nEnter your guess: ").strip().lower()
        if guess not in guess_to_idx:
            print("Word not in guesses.txt, try again.")
            continue
            
        fb_str = input("Enter feedback (0=Gray, 1=Yellow, 2=Green, e.g., 20100): ")
        target_pattern = parse_feedback_input(fb_str)
        
        # Filter down remaining answer indices using the precomputed matrix
        g_idx = guess_to_idx[guess]
        possible_ans_indices = possible_ans_indices[matrix[g_idx, possible_ans_indices] == target_pattern]
        
    if len(possible_ans_indices) == 1:
        print(f"\nSolved! The word is: {answers[possible_ans_indices[0]].upper()}")
    else:
        print("\nNo matching words left in answers.txt.")