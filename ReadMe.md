# Information Theory Wordle Solver

A Python-based Wordle solver powered by **Shannon Entropy** and **Information Theory**. Instead of relying on hardcoded heuristics or simple letter-frequency counts, this solver evaluates every valid guess by calculating how many **bits of information** it is expected to reveal about the hidden answer.

---

## Credits & Inspiration

This project is directly inspired by **Grant Sanderson ([3Blue1Brown](https://youtube.com))** and his visual breakdown of how information theory applies to Wordle:

* **Main Video:** [Solving Wordle using information theory](https://youtube.com) by 3Blue1Brown
* **Follow-up Addendum:** [Oh, wait, actually the best Wordle opener is not "crane"…](https://youtube.com) by 3Blue1Brown
* **Written Lesson:** [3Blue1Brown — Solving Wordle using information theory](https://3blue1brown.com)

---

## How the Math Works (Information Theory)

### 1. Measuring Uncertainty in Bits
At the start of a game, there are N = 2,315 possible secret answers. Each observation (guess + color feedback) narrows down that space of possibilities. 

In information theory, **1 bit** of information is defined as an observation that cuts the space of possibilities in half:
* Cutting possibilities in half $(\frac{1}{2})$ = **1 bit**
* Cutting possibilities to a quarter $(\frac{1}{4})$ = **2 bits**
* Cutting possibilities to one-eighth $(\frac{1}{8})$ = **3 bits**

If a color pattern occurs with probability p, the exact amount of information I gained from seeing that pattern is:

$I = \log_2\left(\frac{1}{p}\right) = -\log_2(p)$

### 2. Encoding Wordle Feedback in Base-3
Every 5-letter guess produces one of three tile states per letter:
* `0` = **Gray** (Absent)
* `1` = **Yellow** (Present, wrong spot)
* `2` = **Green** (Correct spot)

Because there are 3 states across 5 positions, there are 3⁵ = 243 possible feedback patterns. Each pattern can be uniquely compressed into an integer from `0` to `242` using base-3 conversion:

\[\text{Pattern ID} = \sum_{i=0}^{4} \text{tile}_i \cdot 3^i\]

### 3. Expected Information (Shannon Entropy)
When evaluating a candidate guess, we don't know which of the 243 color patterns we will get back—each pattern $(x_i)$ has some probability $(p(x_i))$ of occurring based on how many remaining answers produce that pattern.

To score a guess, we compute the **expected value of information**, known as **Shannon Entropy** $(E[I])$:

$E[I] = \sum_{i=0}^{242} p(x_i) \cdot \log_2\left(\frac{1}{p(x_i)}\right)$

* **High Entropy:** The guess splits the remaining answers evenly across many different color buckets, guaranteeing a massive reduction in possibilities no matter what pattern comes back.
* **Low Entropy:** Most remaining answers produce the same color pattern (e.g., all grays), leaving you with a huge cluster of words still uneliminated.

### 4. Tie-Breaking with p(word)
When two candidate guesses yield nearly identical expected information, the solver breaks ties using p(word)—the probability that the guess itself is the actual secret answer—allowing it to pivot smoothly from broad exploration early on to winning the game.

---

## Project Structure

```text
wordle-solver/
├── backend/
│   └── utils.py              # Base-3 pattern matcher, matrix builder, and Shannon entropy scorer
├── words/
│   ├── possible_answers.txt  # 2,315 curated Wordle solution words
│   └── all_guesses.txt       # 14,855 valid 5-letter dictionary guesses
├── patterns.npy              # Auto-generated NumPy lookup table (14,855 x 2,315)
└── main.py                   # Interactive CLI solver
```

---

## Installation & Usage

### 1. Install Dependencies
```bash
pip install numpy tqdm
```

### 2. Run the Interactive CLI Solver
```bash
python main.py
```
* **First Run:** Builds and caches the `14,855 × 2,315` pattern lookup table into `patterns.npy` (~34 MB). Subsequent runs load instantaneously.
* **Input Format:** Enter your guess, then input the resulting tile feedback using `0` (Gray), `1` (Yellow), and `2` (Green) — e.g., `20100`.
