def interpolation_search(A, K):
    i, j = 0, len(A) - 1

    while i <= j and A[i] <= K <= A[j]:
        if A[i] == A[j]:
            return i if A[i] == K else -1

        mid = i + (j - i) * (K - A[i]) // (A[j] - A[i])

        if A[mid] == K:
            return mid
        elif A[mid] < K:
            i = mid + 1
        else:
            j = mid - 1

    return -1


if __name__ == "__main__":
    P = [12, 19, 27, 33, 41, 48, 56, 62, 70, 77, 85, 93]
    Q = [2, 3, 5, 6, 8, 9, 11, 12, 14, 15, 17, 2048]

    KP = 85
    KQ = 9

    print("Larik P:", P)
    print("Larik Q:", Q)
    print()
    print(f"Cari KP = {KP} pada P -> indeks: {interpolation_search(P, KP)}")
    print(f"Cari KQ = {KQ} pada Q -> indeks: {interpolation_search(Q, KQ)}")
    print(f"Cari K = 50 pada P (tidak ada, di dalam rentang) -> indeks: {interpolation_search(P, 50)}")
    print(f"Cari K = 100 pada P (tidak ada, di luar rentang) -> indeks: {interpolation_search(P, 100)}")
    print(f"Cari K = 42 pada [42] (uji satu elemen) -> indeks: {interpolation_search([42], 42)}")
