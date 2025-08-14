#include <iostream>
#include <vector>
#include <fstream>
#include <chrono>
#include <ctime>
#include <iomanip>
#include <filesystem>

#include "gem5/m5ops.h"

using namespace std;

vector<vector<int>> add(const vector<vector<int>>& A, const vector<vector<int>>& B) {
    int n = A.size();
    vector<vector<int>> C(n, vector<int>(n));
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            C[i][j] = A[i][j] + B[i][j];
        }
    }
    return C;
}

vector<vector<int>> subtract(const vector<vector<int>>& A, const vector<vector<int>>& B) {
    int n = A.size();
    vector<vector<int>> C(n, vector<int>(n));
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            C[i][j] = A[i][j] - B[i][j];
        }
    }
    return C;
}

vector<vector<int>> strassenMultiply(const vector<vector<int>>& A, const vector<vector<int>>& B) {
    int n = A.size();

    if (n == 1) {
        vector<vector<int>> C(1, vector<int>(1));
        C[0][0] = A[0][0] * B[0][0];
        return C;
    }

    int newSize = n / 2;
    vector<vector<int>> a11(newSize, vector<int>(newSize));
    vector<vector<int>> a12(newSize, vector<int>(newSize));
    vector<vector<int>> a21(newSize, vector<int>(newSize));
    vector<vector<int>> a22(newSize, vector<int>(newSize));
    vector<vector<int>> b11(newSize, vector<int>(newSize));
    vector<vector<int>> b12(newSize, vector<int>(newSize));
    vector<vector<int>> b21(newSize, vector<int>(newSize));
    vector<vector<int>> b22(newSize, vector<int>(newSize));

    for (int i = 0; i < newSize; i++) {
        for (int j = 0; j < newSize; j++) {
            a11[i][j] = A[i][j];
            a12[i][j] = A[i][j + newSize];
            a21[i][j] = A[i + newSize][j];
            a22[i][j] = A[i + newSize][j + newSize];

            b11[i][j] = B[i][j];
            b12[i][j] = B[i][j + newSize];
            b21[i][j] = B[i + newSize][j];
            b22[i][j] = B[i + newSize][j + newSize];
        }
    }

    vector<vector<int>> p1 = strassenMultiply(a11, subtract(b12, b22));
    vector<vector<int>> p2 = strassenMultiply(add(a11, a12), b22);
    vector<vector<int>> p3 = strassenMultiply(add(a21, a22), b11);
    vector<vector<int>> p4 = strassenMultiply(a22, subtract(b21, b11));
    vector<vector<int>> p5 = strassenMultiply(add(a11, a22), add(b11, b22));
    vector<vector<int>> p6 = strassenMultiply(subtract(a12, a22), add(b21, b22));
    vector<vector<int>> p7 = strassenMultiply(subtract(a11, a21), add(b11, b12));

    vector<vector<int>> c11 = add(subtract(add(p5, p4), p2), p6);
    vector<vector<int>> c12 = add(p1, p2);
    vector<vector<int>> c21 = add(p3, p4);
    vector<vector<int>> c22 = subtract(subtract(add(p5, p1), p3), p7);

    vector<vector<int>> C(n, vector<int>(n));
    for (int i = 0; i < newSize; i++) {
        for (int j = 0; j < newSize; j++) {
            C[i][j] = c11[i][j];
            C[i][j + newSize] = c12[i][j];
            C[i + newSize][j] = c21[i][j];
            C[i + newSize][j + newSize] = c22[i][j];
        }
    }

    return C;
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

    vector<vector<int>> result = strassenMultiply(matrix1, matrix2);

    filesystem::create_directories("logs/");
    auto now = chrono::system_clock::now();
    auto in_time_t = chrono::system_clock::to_time_t(now);
    stringstream time_ss;
    time_ss << put_time(localtime(&in_time_t), "%Y_%m_%d_%H_%M_%S");
    string filename = "matrix_multiplication__log_" + time_ss.str() + ".log";
    logMatrix(matrix1, "matrix1", "logs/" + filename);
    logMatrix(matrix2, "matrix2", "logs/" + filename);
    logMatrix(result, "result", "logs/" + filename);

    m5_exit(0);

    return 0;
}