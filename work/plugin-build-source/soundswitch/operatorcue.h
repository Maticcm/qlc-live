#pragma once
#include <array>
#include <cstdint>
#include <algorithm>
#include <chrono>

// A local, momentary cue. Never store an active mode byte in m_universes.
// All access is under the device data mutex. Hardware interlock remains required.
struct OperatorCue {
    using Clock = std::chrono::steady_clock;
    using Values = std::array<int,7>;
    Values value{};
    Clock::time_point deadline{}, expires{};
    bool active=false;
    void clear() { active=false; }
    bool valid(Clock::time_point now) const {
        return active && now<deadline && now<expires;
    }
    bool update(bool start, const Values &v, Clock::time_point now) {
        if (v[0]<1 || v[0]>13 || v[1]<1 ||
            std::any_of(v.begin()+1,v.end(),[](int n){return n<0 || n>127;})) {
            clear(); return false;
        }
        if (start && !active) {
            deadline=now+std::chrono::seconds(2);
            value=v;
        } else if (start || !valid(now) || value!=v) {
            clear(); return false;
        }
        expires=now+std::chrono::milliseconds(180);
        active=true;
        return true;
    }
    static bool dark(const std::array<std::uint8_t,512> &frame) {
        return std::none_of(frame.begin(),frame.end(),[](auto b){return b!=0;});
    }
    void apply(std::array<std::uint8_t,512> &frame, Clock::time_point now) {
        if (!valid(now) || dark(frame)) { clear(); return; }
        frame[300]=192;
        frame[301]=0;
        frame[302]=std::uint8_t((value[0]-1)*8);
        for (int i=1;i<7;++i) frame[302+i]=std::uint8_t(value[i]);
    }
};
