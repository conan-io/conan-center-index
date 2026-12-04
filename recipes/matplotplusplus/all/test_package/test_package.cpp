#include <tuple>
#include <iostream>
#include <matplot/matplot.h>
int main() {
    const std::tuple<int, int, int> version = matplot::backend::gnuplot::gnuplot_version();
    std::cout << "Gnuplot version: " << std::get<0>(version) << "." << std::get<1>(version) << "." << std::get<2>(version) << std::endl;
    return 0;
}
