// Key = value configuration, one file per setup (node/config/*.conf). Lines starting with # are comments,
// and anything after a # on a line is ignored. Command-line arguments of the form key=value override the file.
#pragma once

#include <map>
#include <string>

class Config {
public:
    static Config load(const std::string& path);
    void set(const std::string& key, const std::string& value) { values_[key] = value; }

    std::string str(const std::string& key, const std::string& fallback) const;
    double num(const std::string& key, double fallback) const;
    bool flag(const std::string& key, bool fallback) const;
    bool has(const std::string& key) const { return values_.count(key) > 0; }
    const std::map<std::string, std::string>& all() const { return values_; }

private:
    std::map<std::string, std::string> values_;
};
