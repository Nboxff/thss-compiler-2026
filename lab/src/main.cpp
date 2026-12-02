#include <iostream>
#include <string>

int main(int argc, char *argv[]) {
  if (argc < 2 || argv[1][0] == '-') {
    std::cerr << "Usage: compiler <input.sy> [-emit-llvm <output.ll>] "
                 "[-S <output.asm>]\n";
    return 1;
  }

  const std::string inputPath = argv[1];
  std::string llvmPath;
  std::string asmPath;
  for (int i = 2; i < argc; ++i) {
    const std::string option = argv[i];
    if (option != "-emit-llvm" && option != "-S") {
      std::cerr << "Unknown option: " << option << '\n';
      return 1;
    }
    if (i + 1 == argc || argv[i + 1][0] == '\0' || argv[i + 1][0] == '-') {
      std::cerr << "Missing output path for " << option << '\n';
      return 1;
    }
    if (option == "-emit-llvm") {
      llvmPath = argv[++i];
    } else {
      asmPath = argv[++i];
    }
  }

  if (llvmPath.empty() && asmPath.empty()) {
    std::cerr << "Specify an output with -emit-llvm or -S.\n";
    return 1;
  }

  // TODO: Compile inputPath and write the requested outputs.
  std::cerr << "Compilation is not implemented yet: " << inputPath << '\n';
  return 1;
}
