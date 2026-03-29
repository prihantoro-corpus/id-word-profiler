<<<<<<< HEAD
#!/usr/bin/env python3
import re

PRONOMINAL_SE = {
    "semua", "segala", "sesuatu", "seseorang",
    "sebagian", "sejumlah", "sekelompok"
}

BLOCK_KU_PREFIX = {
    "kuliah", "kuning", "kurang"
}

BLOCK_KU_MU_SUFFIX = {
    "aku", "kamu", "ilmu", "tamu"
}


def tokenize_word(word):
    prefix_tokens = []
    suffix_tokens = []
    W = word.lower()

    # RULE 0 — very short
    if len(W) <= 3:
        return [W]

    # RULE 1 — proklitik ku-
    if W.startswith("ku"):
        remainder = W[2:]
        if len(remainder) >= 4 and W not in BLOCK_KU_PREFIX:
            prefix_tokens.append("ku")
            W = remainder

    # RULE 2 — enklitik -nya
    if W.endswith("nya") and len(W) > 5:
        if W.startswith("se"):
            base = W[:-3]
            if base in PRONOMINAL_SE:
                W = base
                suffix_tokens.insert(0, "nya")
        else:
            W = W[:-3]
            suffix_tokens.insert(0, "nya")

    # RULE 3 — enklitik -ku / -mu
    if W.endswith("ku") or W.endswith("mu"):
        suffix = W[-2:]
        base = W[:-2]
        if len(base) >= 4 and W not in BLOCK_KU_MU_SUFFIX:
            W = base
            suffix_tokens.insert(0, suffix)

    return prefix_tokens + [W] + suffix_tokens


def tokenize_text(text):
    # kata ATAU simbol
    raw_tokens = re.findall(r"\w+|[^\w\s]", text)
    result = []
    for tok in raw_tokens:
        if tok.isalnum():
            result.extend(tokenize_word(tok))
        else:
            result.append(tok)
    return result


if __name__ == "__main__":
    text = input("Input text: ").strip()
    for t in tokenize_text(text):
        print(t)
=======
#!/usr/bin/env python3
import re

PRONOMINAL_SE = {
    "semua", "segala", "sesuatu", "seseorang",
    "sebagian", "sejumlah", "sekelompok"
}

BLOCK_KU_PREFIX = {
    "kuliah", "kuning", "kurang"
}

BLOCK_KU_MU_SUFFIX = {
    "aku", "kamu", "ilmu", "tamu"
}


def tokenize_word(word):
    prefix_tokens = []
    suffix_tokens = []
    W = word.lower()

    # RULE 0 — very short
    if len(W) <= 3:
        return [W]

    # RULE 1 — proklitik ku-
    if W.startswith("ku"):
        remainder = W[2:]
        if len(remainder) >= 4 and W not in BLOCK_KU_PREFIX:
            prefix_tokens.append("ku")
            W = remainder

    # RULE 2 — enklitik -nya
    if W.endswith("nya") and len(W) > 5:
        if W.startswith("se"):
            base = W[:-3]
            if base in PRONOMINAL_SE:
                W = base
                suffix_tokens.insert(0, "nya")
        else:
            W = W[:-3]
            suffix_tokens.insert(0, "nya")

    # RULE 3 — enklitik -ku / -mu
    if W.endswith("ku") or W.endswith("mu"):
        suffix = W[-2:]
        base = W[:-2]
        if len(base) >= 4 and W not in BLOCK_KU_MU_SUFFIX:
            W = base
            suffix_tokens.insert(0, suffix)

    return prefix_tokens + [W] + suffix_tokens


def tokenize_text(text):
    # kata ATAU simbol
    raw_tokens = re.findall(r"\w+|[^\w\s]", text)
    result = []
    for tok in raw_tokens:
        if tok.isalnum():
            result.extend(tokenize_word(tok))
        else:
            result.append(tok)
    return result


if __name__ == "__main__":
    text = input("Input text: ").strip()
    for t in tokenize_text(text):
        print(t)
>>>>>>> fe6f643 (Initial commit: Indonesian Word Profiler with wordlists)
