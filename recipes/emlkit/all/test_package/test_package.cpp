#include <eml/eml.hpp>

#include <iostream>

int main() {
  eml::Rng rng(1);
  eml::Mat X(100, 3);
  eml::Vec y(100);
  for (eml::Index i = 0; i < 100; ++i) {
    for (eml::Index j = 0; j < 3; ++j) X(i, j) = rng.normal();
    y[i] = 2 * X(i, 0) - X(i, 1) + 0.5 * X(i, 2) + 0.001 * rng.normal();
  }
  eml::Ridge ridge(0.001);
  ridge.fit(X, y);
  const eml::Vec pred = ridge.predict(X);
  const eml::Real r2 = eml::metrics::r2_score(y, pred);
  std::cout << "ridge r2 = " << r2 << " backend=" << eml::active_backend().info().name << "\n";
  return r2 > 0.99 ? 0 : 1;
}
