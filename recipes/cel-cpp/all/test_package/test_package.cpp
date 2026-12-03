#include <iostream>

#include "absl/status/statusor.h"
#include "cel/expr/syntax.pb.h"
#include "parser/parser.h"

int main() {
    absl::StatusOr<cel::expr::ParsedExpr> parsed = google::api::expr::parser::Parse("1 + 2 == 3");
    if (!parsed.ok()) {
        std::cerr << parsed.status() << std::endl;
        return 1;
    }
    std::cout << "Parsed CEL expression: " << parsed->expr().ShortDebugString() << std::endl;
    return 0;
}
