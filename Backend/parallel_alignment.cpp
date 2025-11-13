#include <bits/stdc++.h>
#include <omp.h>
#include "common.h"
using namespace std;

int main(int argc, char* argv[]) {
    string seq1, seq2;
    ifstream f1(argv[1]), f2(argv[2]);
    f1 >> seq1; f2 >> seq2;

    int n = seq1.size(), m = seq2.size();
    vector<vector<int>> dp(n+1, vector<int>(m+1, 0));

    auto start = omp_get_wtime();

    // Initialization
    #pragma omp parallel for
    for (int i = 0; i <= max(n, m); i++) {
        if (i <= n) dp[i][0] = i * GAP;
        if (i <= m) dp[0][i] = i * GAP;
    }

    // Parallel wavefront
    #pragma omp parallel
    {
        for (int k = 1; k <= n + m - 1; k++) {
            #pragma omp for schedule(static, 32)
            for (int i = max(1, k - m + 1); i <= min(n, k); i++) {
                int j = k - i + 1;
                if (j >= 1 && j <= m) {
                    int matchScore = (seq1[i-1] == seq2[j-1]) ? MATCH : MISMATCH;
                    dp[i][j] = max({ dp[i-1][j-1] + matchScore,
                                     dp[i-1][j] + GAP,
                                     dp[i][j-1] + GAP });
                }
            }
        }
    }

    auto end = omp_get_wtime();
    double duration = (end - start) * 1000;

    cout << "Parallel Time: " << duration << " ms\n";
    cout << "Alignment Score: " << dp[n][m] << "\n";
return 0;
}
