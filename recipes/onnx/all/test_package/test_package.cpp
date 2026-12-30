#include <onnx/defs/schema.h>

int main() {
    onnx::ModelProto model;
    model.set_ir_version(onnx::IR_VERSION);
    return onnx::OpSchemaRegistry::Instance() == nullptr || model.SerializeAsString().empty();
}
