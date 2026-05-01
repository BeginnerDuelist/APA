# APA - Calculul lui e (secvential si MPI), realizat de Buza Catalin

Acest proiect compara calculul numarului `e` folosind:
- varianta secventiala (`e_secvential.c`)
- varianta paralela cu MPI (`e_mpi.c`)
- benchmark automat + grafice (`benchmark_mpi.py`)

## Cerinte

- GCC
- OpenMPI (`mpicc`, `mpirun`)
- Python 3
- pachete Python: `matplotlib`, `numpy`

## Pornire rapida

### 1) Compilare varianta secventiala

```bash
gcc -O2 -o e_secvential e_secvential.c
```

### 2) Rulare varianta secventiala

```bash
./e_secvential
```

### 3) Compilare varianta MPI

```bash
mpicc -O2 -o e_mpi e_mpi.c
```

### 4) Rulare varianta MPI (exemplu 4 procese)

```bash
mpirun --allow-run-as-root --oversubscribe -np 4 ./e_mpi
```

## Rulare benchmark + generare grafic

### 1) Instalare dependente Python

```bash
pip install matplotlib numpy
```

### 2) Ruleaza benchmark-ul

```bash
python benchmark_mpi.py
```

La final se genereaza fisierul:

```text
grafice_mpi.png
```

## Fisiere principale

- `e_secvential.c` - implementare secventiala
- `e_mpi.c` - implementare paralela MPI
- `benchmark_mpi.py` - ruleaza benchmark-uri si salveaza grafice

Pentru mai multe detalii, consultati raportul PDF: `Raport_APA_Buza_Catalin.pdf`.
