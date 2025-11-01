import string
import random
import math
from collections import Counter
from ngram_score import ngram_score

# Frequência das letras em inglês (mais comuns primeiro)
MOST_FREQUENCY_LETTERS = [
    'E', 'T', 'A', 'O', 'N', 'R', 'I', 'S', 'H', 'D', 'L', 'F', 'C',
    'M', 'U', 'G', 'Y', 'P', 'W', 'B', 'V', 'K', 'J', 'X', 'Z', 'Q'
]


def binaryToASCII(items):
    values = []
    for item in items:
        value = int(item, 2)
        if value == 32:
            values.append(' ')
        else:
            values.append(chr(((value - 65) % 26) + 65))
    return "".join(values)


def mapa(seed: int):
    maiusculas = list(string.ascii_uppercase)
    minusculas = list(string.ascii_lowercase)
    shuffled = minusculas.copy()
    random.Random(seed).shuffle(shuffled)
    return dict(zip(maiusculas, shuffled))

def letras_por_frequencia(texto: str) -> list[str]:
    texto = texto.replace(" ", "")
    contagem = Counter(texto)
    letras_ordenadas = [letra for letra, _ in contagem.most_common()]
    return letras_ordenadas


def gera_mapeamento(ENGLISH_MOST_FREQUENT_LETTERS, cipher_freq):
    mapeamento = {}
    for idx, l in enumerate(cipher_freq):
        if idx < len(ENGLISH_MOST_FREQUENT_LETTERS):
            mapeamento[l] = ENGLISH_MOST_FREQUENT_LETTERS[idx]
    return mapeamento


def substituir(texto, mapeamento):
    output = ""
    for l in texto:
        if l == ' ':
            output += l
        else:
            output += mapeamento.get(l, l)
    return output


# --- Algoritmo principal: Recozimento Simulado ----------------------------

def simulated_annealing(texto_decifrado, fit,
                        temp_inicial=10.0, temp_final=0.1,
                        alpha=0.95, iter_por_temp=1000):

    print(texto_decifrado)
    cipher_freq = letras_por_frequencia(texto_decifrado)
    chave_atual = MOST_FREQUENCY_LETTERS.copy()
    mapeamento = gera_mapeamento(chave_atual, cipher_freq)

    texto_atual = substituir(texto_decifrado, mapeamento)
    score_atual = fit.score(texto_atual.replace(" ", ""))

    melhor_texto = texto_atual
    melhor_score = score_atual

    temperatura = temp_inicial

    print(f"Iniciando recozimento simulado...")
    print(f"Score inicial: {melhor_score:.2f}")

    while temperatura > temp_final:
        for _ in range(iter_por_temp):
            # (swap aleatório)
            i, j = random.sample(range(len(chave_atual)), 2)
            chave_vizinha = chave_atual.copy()
            chave_vizinha[i], chave_vizinha[j] = chave_vizinha[j], chave_vizinha[i]

            mapeamento_vizinho = gera_mapeamento(chave_vizinha, cipher_freq)
            texto_vizinho = substituir(texto_decifrado, mapeamento_vizinho)
            score_vizinho = fit.score(texto_vizinho.replace(" ", ""))

            delta = score_vizinho - score_atual

            # aceita se melhorou ou com probabilidade dependente da temperatura
            if delta > 0 or random.random() < math.exp(delta / temperatura):
                chave_atual = chave_vizinha
                score_atual = score_vizinho
                texto_atual = texto_vizinho

                if score_atual > melhor_score:
                    print(texto_atual)
                    melhor_score = score_atual
                    melhor_texto = texto_atual

        temperatura *= alpha
        print(f"T={temperatura:.2f}, melhor_score={melhor_score:.2f}")

    print("Melhor texto encontrado:\n")
    print(melhor_texto)


# --- Entrada principal ----------------------------------------------------

def main():
    with open("encoded.txt", "r") as f:
        data = f.read()

    items = data.split()
    fit = ngram_score("quadgrams.txt")

    texto_decifrado = binaryToASCII(items)
    print("texto_decifrado: " + texto_decifrado)
    simulated_annealing(texto_decifrado, fit)


if __name__ == "__main__":
    main()
