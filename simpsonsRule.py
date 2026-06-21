def simpsonsRule(func, a, b):
    n = len(func) - 1

    s = func[0] + func[n]

    for i in range(2, n, 2):
        s += 2 * func[i]

    for i in  range(1, n, 2):
        s += 4 * func[i]

    s *= (b - a) / (3 * n)

    return s