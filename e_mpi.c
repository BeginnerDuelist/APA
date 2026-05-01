#include <stdio.h>
#include "mpi.h"

#define N_TERMS  50000
#define REPEATS  10000

int main(int argc, char** argv) {
    int rank, size;

    MPI_Init(&argc, &argv);
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);

    double start_time = MPI_Wtime();

    int local_reps = REPEATS / size;
    int remainder  = REPEATS % size;
    if (rank < remainder) local_reps++;

    double local_result = 0.0;

    for (int rep = 0; rep < local_reps; rep++) {
        double sum  = 0.0;
        double fact = 1.0;

        for (int n = 0; n < N_TERMS; n++) {
            if (n > 0) fact *= n;
            sum += 1.0 / fact;
        }

        local_result += sum;
    }

    double global_result = 0.0;
    MPI_Reduce(&local_result, &global_result, 1, MPI_DOUBLE,
               MPI_SUM, 0, MPI_COMM_WORLD);

    double end_time = MPI_Wtime();

    if (rank == 0) {
        double e = global_result / REPEATS;

        printf("e (MPI, %d proc) = %.15f\n", size, e);
        printf("e (referinta)   = 2.718281828459045\n");
        printf("Eroare          = %.2e\n",  e - 2.718281828459045);
        printf("Timp executie   = %.6f secunde\n", end_time - start_time);
        printf("Termeni folositi: %d | Repetari: %d\n", N_TERMS, REPEATS);
    }

    MPI_Finalize();
    return 0;
}
