#include <bits/stdc++.h>
#include "common.h"
using namespace std;

int main(int argc, char* argv[]) {
    string seq1, seq2;
    ifstream f1(argv[1]), f2(argv[2]);
    f1 >> seq1; 
    f2 >> seq2;

    int n = seq1.size(), m = seq2.size();
    vector<vector<int>> dp(n+1, vector<int>(m+1, 0));

    auto start = chrono::high_resolution_clock::now();

    // Initialize
    for (int i = 0; i <= n; i++) dp[i][0] = i * GAP;
    for (int j = 0; j <= m; j++) dp[0][j] = j * GAP;

    // Fill matrix
    for (int i = 1; i <= n; i++) {
        for (int j = 1; j <= m; j++) {

            int matchScore = (seq1[i-1] == seq2[j-1]) ? MATCH : MISMATCH;

            int diag = dp[i-1][j-1] + matchScore;
            int up   = dp[i-1][j] + GAP;
            int left = dp[i][j-1] + GAP;

            dp[i][j] = max(diag, max(up, left));
        }
    }

    auto end = chrono::high_resolution_clock::now();
    double duration = chrono::duration<double, milli>(end - start).count();

    cout << "Serial Time: " << duration << " ms\n";
    cout << "Alignment Score: " << dp[n][m] << "\n";

    return 0;
}
