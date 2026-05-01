#include <stdio.h>
#include <time.h>

#define N_TERMS  50000
#define REPEATS  10000

int main() {
    double result = 0.0;

    struct timespec start, end;
    clock_gettime(CLOCK_MONOTONIC, &start);

    for (int rep = 0; rep < REPEATS; rep++) {
        double sum  = 0.0;
        double fact = 1.0;

        for (int n = 0; n < N_TERMS; n++) {
            if (n > 0) fact *= n;
            sum += 1.0 / fact;
        }

        result += sum;
    }

    clock_gettime(CLOCK_MONOTONIC, &end);

    double elapsed = (end.tv_sec  - start.tv_sec) +
                     (end.tv_nsec - start.tv_nsec) / 1e9;

    double e = result / REPEATS;

    printf("e (secvential)  = %.15f\n", e);
    printf("e (referinta)   = 2.718281828459045\n");
    printf("Eroare          = %.2e\n",  e - 2.718281828459045);
    printf("Timp executie   = %.6f secunde\n", elapsed);
    printf("Termeni folositi: %d | Repetari: %d\n", N_TERMS, REPEATS);

    return 0;
}
