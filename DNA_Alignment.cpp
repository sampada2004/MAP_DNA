#include <iostream>
#include <vector>
#include <string>
#include <algorithm>
#include <omp.h>
#include <chrono>

using namespace std;

const int MATCH = 2;
const int MISMATCH = -1;
const int GAP = -2;

// Function to compute score between two characters
inline int score(char a, char b) {
    return (a == b) ? MATCH : MISMATCH;
}

#include <random>

string random_dna(int size) {
    static const char bases[] = {'A', 'T', 'C', 'G'};
    string seq;
    seq.reserve(size);
    for (int i = 0; i < size; ++i)
        seq += bases[rand() % 4];
    return seq;
}

// Serial Needleman–Wunsch Alignment
int serial_alignment(const string &A, const string &B) {
    int n = A.size(), m = B.size();
    vector<vector<int>> dp(n + 1, vector<int>(m + 1, 0));

    // Initialize
    for (int i = 0; i <= n; i++) dp[i][0] = i * GAP;
    for (int j = 0; j <= m; j++) dp[0][j] = j * GAP;

    // Fill matrix serially
    for (int i = 1; i <= n; i++) {
        for (int j = 1; j <= m; j++) {
            int matchScore = dp[i - 1][j - 1] + score(A[i - 1], B[j - 1]);
            int deleteScore = dp[i - 1][j] + GAP;
            int insertScore = dp[i][j - 1] + GAP;
            dp[i][j] = max({matchScore, deleteScore, insertScore});
        }
    }

    return dp[n][m];
}

// Parallel Needleman–Wunsch using OpenMP (Wavefront)
int parallel_alignment(const string &A, const string &B, int num_threads) {
    int n = A.size(), m = B.size();
    vector<vector<int>> dp(n + 1, vector<int>(m + 1, 0));

    // Initialize
    for (int i = 0; i <= n; i++) dp[i][0] = i * GAP;
    for (int j = 0; j <= m; j++) dp[0][j] = j * GAP;

    omp_set_num_threads(num_threads);

    // Fill diagonals in parallel
    for (int wave = 2; wave <= n + m; wave++) {
        #pragma omp parallel for
        for (int i = 1; i <= n; i++) {
            int j = wave - i;
            if (j >= 1 && j <= m) {
                int matchScore = dp[i - 1][j - 1] + score(A[i - 1], B[j - 1]);
                int deleteScore = dp[i - 1][j] + GAP;
                int insertScore = dp[i][j - 1] + GAP;
                dp[i][j] = max({matchScore, deleteScore, insertScore});
            }
        }
    }

    return dp[n][m];
}

int main() {
    srand(time(0));  // seed random generator

int size = 5000; // you can change to 10000 later for benchmarking
string seqA = random_dna(size);
string seqB = random_dna(size);

cout << "DNA Sequence Alignment using Needleman–Wunsch Algorithm\n";
cout << "Sequence A (first 50 bases): " << seqA.substr(0, 5000) << "...\n";
cout << "Sequence B (first 50 bases): " << seqB.substr(0, 5000) << "...\n";




    // Serial Execution
    auto start_serial = chrono::high_resolution_clock::now();
    int serial_score = serial_alignment(seqA, seqB);
    auto end_serial = chrono::high_resolution_clock::now();
    double time_serial = chrono::duration<double>(end_serial - start_serial).count();

    // Parallel Execution
    int num_threads = 4;
    auto start_parallel = chrono::high_resolution_clock::now();
    int parallel_score = parallel_alignment(seqA, seqB, num_threads);
    auto end_parallel = chrono::high_resolution_clock::now();
    double time_parallel = chrono::duration<double>(end_parallel - start_parallel).count();

    // Output results
    cout << "\nSerial Alignment Score: " << serial_score << endl;
    cout << "Serial Execution Time: " << time_serial << " sec\n";

    cout << "\nParallel Alignment Score: " << parallel_score << endl;
    cout << "Parallel Execution Time (" << num_threads << " threads): " << time_parallel << " sec\n";

    cout << "\nSpeedup: " << time_serial / time_parallel << "x" << endl;

    return 0;
}
