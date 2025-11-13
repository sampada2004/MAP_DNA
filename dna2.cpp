#include <iostream>
#include <vector>
#include <string>
#include <algorithm>
#include <omp.h>
#include <chrono>
#include <fstream>

using namespace std;

const int MATCH = 2;
const int MISMATCH = -1;
const int GAP = -2;

inline int score(char a, char b) {
    return (a == b) ? MATCH : MISMATCH;
}

// ------------------------- SERIAL ALIGNMENT -------------------------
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

// ------------------------- PARALLEL ALIGNMENT (Wavefront) -------------------------
int parallel_alignment(const string &A, const string &B, int num_threads) {
    int n = A.size(), m = B.size();
    vector<vector<int>> dp(n + 1, vector<int>(m + 1));

    // Initialize
    for (int i = 0; i <= n; i++) dp[i][0] = i * GAP;
    for (int j = 0; j <= m; j++) dp[0][j] = j * GAP;

    omp_set_num_threads(num_threads);

    // Process wavefront diagonals
    for (int wave = 2; wave <= n + m; wave++) {
        #pragma omp parallel for
        for (int i = 1; i <= n; i++) {
            int j = wave - i;
            if (j >= 1 && j <= m) {
                int matchScore  = dp[i - 1][j - 1] + score(A[i - 1], B[j - 1]);
                int deleteScore = dp[i - 1][j] + GAP;
                int insertScore = dp[i][j - 1] + GAP;
                dp[i][j] = max({matchScore, deleteScore, insertScore});
            }
        }
    }

    return dp[n][m];
}

// ------------------------- MAIN PROGRAM -------------------------
int main() {

    // ----------------- Read input files -----------------
    ifstream file1("random1.txt");
    ifstream file2("random2.txt");

    if (!file1 || !file2) {
        cout << "Error: random1.txt or random2.txt not found!\n";
        return 1;
    }

    string seqA, seqB;
    file1 >> seqA;
    file2 >> seqB;

    file1.close();
    file2.close();

    cout << "DNA Sequence Alignment using Needleman–Wunsch Algorithm\n";
    cout << "Loaded sequences from random1.txt and random2.txt\n";
    cout << "Length A: " << seqA.size() << "\n";
    cout << "Length B: " << seqB.size() << "\n";

    // Serial Alignment
    auto start_serial = chrono::high_resolution_clock::now();
    int serial_score = serial_alignment(seqA, seqB);
    auto end_serial = chrono::high_resolution_clock::now();
    double time_serial = chrono::duration<double>(end_serial - start_serial).count();

    // Parallel Alignment
    int num_threads = 4;
    auto start_parallel = chrono::high_resolution_clock::now();
    int parallel_score = parallel_alignment(seqA, seqB, num_threads);
    auto end_parallel = chrono::high_resolution_clock::now();
    double time_parallel = chrono::duration<double>(end_parallel - start_parallel).count();

    // Results
    cout << "\nSerial Alignment Score: " << serial_score << "\n";
    cout << "Serial Execution Time: " << time_serial << " sec\n";

    cout << "\nParallel Alignment Score: " << parallel_score << "\n";
    cout << "Parallel Execution Time (" << num_threads << " threads): "
         << time_parallel << " sec\n";

    cout << "\nSpeedup: " << time_serial / time_parallel << "x\n";

    return 0;
}
