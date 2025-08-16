#include <iostream>
#include <vector>
#include <fstream>
#include <chrono>
#include <ctime>
#include <iomanip>
#include <filesystem>
#include <omp.h>

#include "gem5/m5ops.h"

using namespace std;

vector<vector<int>> matrixMultiply(const vector<vector<int>>& matrix1, const vector<vector<int>>& matrix2) {
    int n = matrix1.size();
    int m = matrix1[0].size();
    int p = matrix2[0].size();

    vector<vector<int>> matrix3(n, vector<int>(p, 0));
    int max_threads = omp_get_max_threads();

    #pragma omp parallel for num_threads(max_threads)
    for (int i = 0; i < n; ++i) {
        for (int k = 0; k < m; ++k) {
            for (int j = 0; j < p; ++j) {
                matrix3[i][j] += matrix1[i][k] * matrix2[k][j];
            }
        }
    }

    return matrix3;
}

vector<vector<int>> createMatrix(int rows, int cols) {
    vector<vector<int>> matrix(rows, vector<int>(cols));
    for (int i = 0; i < rows; ++i) {
        for (int j = 0; j < cols; ++j) {
            matrix[i][j] = rand();
        }
    }
    return matrix;
}

void logMatrix(const vector<vector<int>>& matrix, const string& matrixName, const string& fileName) {
    ofstream file(fileName, ios::app);
    if (!file) {
        cerr << "Error opening file: " << fileName << endl;
        return;
    }
    file << matrixName << endl;
    file << "[" << endl;
    for (const auto& row : matrix) {
        file << "[ ";
        for (const auto& elem : row) {
            file << elem << " ";
        }
        file << "]" << endl;
    }
    file << "]" << endl;
    file << "------------------------------------------------------------------------------------------------------------------" << endl;
    file.close();
}

int main() {
    int n = 128;

    vector<vector<int>> matrix1 = createMatrix(n, n);
    vector<vector<int>> matrix2 = createMatrix(n, n);

    vector<vector<int>> result = matrixMultiply(matrix1, matrix2);

    // filesystem::create_directories("logs/");
    // auto now = chrono::system_clock::now();
    // auto in_time_t = chrono::system_clock::to_time_t(now);
    // stringstream time_ss;
    // time_ss << put_time(localtime(&in_time_t), "%Y_%m_%d_%H_%M_%S");
    // string filename = "matrix_multiplication__log_" + time_ss.str() + ".log";
    // logMatrix(matrix1, "matrix1", "logs/" + filename);
    // logMatrix(matrix2, "matrix2", "logs/" + filename);
    // logMatrix(result, "result", "logs/" + filename);

    m5_exit(0);

    return 0;
}