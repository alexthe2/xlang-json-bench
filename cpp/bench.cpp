#include <chrono>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>

#include <nlohmann/json.hpp>
#include <rapidjson/document.h>

using Clock = std::chrono::high_resolution_clock;

static std::vector<std::string> load_lines(const std::string& path) {
    std::ifstream in(path, std::ios::binary);
    if (!in) throw std::runtime_error("cannot open file");
    std::vector<std::string> v;
    std::string s;
    while (std::getline(in, s)) {
        if (!s.empty() && s.back() == '\r') s.pop_back();
        v.emplace_back(std::move(s));
    }
    return v;
}

template<class F>
static void bench(const char* label, const std::vector<std::string>& lines, F f) {
    // warmup
    auto warm_end = Clock::now() + std::chrono::seconds(1);
    size_t i = 0;
    while (Clock::now() < warm_end) { f(lines[i++ % lines.size()]); }
    // run
    size_t count = 0;
    auto start = Clock::now();
    auto end = start + std::chrono::seconds(3);
    i = 0;
    while (Clock::now() < end) { f(lines[i++ % lines.size()]); ++count; }
    double elapsed = std::chrono::duration<double>(Clock::now() - start).count();
    std::cout << label << " " << (count/elapsed) << " items/s\n";
}

int main(int argc, char** argv) {
    std::string path = "/work/messages.ndjson";
    if (argc > 1) path = argv[1];
    auto lines = load_lines(path);
    std::cout << "dataset: " << lines.size() << " items\n";

    bench("cpp nlohmann/json parse", lines, [&](const std::string& s){
        auto v = nlohmann::json::parse(s, nullptr, /*allow_exceptions*/true, /*ignore_comments*/ false);
        (void)v;
    });

    bench("cpp RapidJSON parse   ", lines, [&](const std::string& s){
        rapidjson::Document d;
        d.Parse(s.c_str(), s.size());
        if (d.HasParseError()) throw std::runtime_error("rapidjson parse error");
    });
}
