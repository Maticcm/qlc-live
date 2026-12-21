#pragma once
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>

// Apply to a transient copy of one Micro frame. No strobe in cached DMX.
struct ManualGate {
    using Clock = std::chrono::steady_clock;
    Clock::time_point expires{};
    int mask=0, depth=0, period=0, step=0;
    void clear() { mask=0; }
    bool valid(Clock::time_point now) const { return mask && now<expires; }
    void update(int selected, double hz, int amount, Clock::time_point now) {
        if (selected<1 || selected>255 || !std::isfinite(hz) || hz<1 || hz>20 ||
            amount<1 || amount>100) { clear(); return; }
        const int frames=int(std::lround(40./hz));
        if (!valid(now) || period!=frames || mask!=selected) step=0;
        mask=selected;
        period=frames;
        depth=amount;
        expires=now+std::chrono::milliseconds(350);
    }
    void apply(std::array<std::uint8_t,512> &frame, Clock::time_point now) {
        if (!valid(now)) { clear(); return; }
        constexpr int masters[]={168,232,264,198,121,101,115,141};
        for (int i=0;i<8;++i) {
            if (!(mask & (1<<i))) continue;
            const int a=masters[i]-1;
            if (!frame[a]) continue;
            // PicoSpot 45 11CH, shutter 10..255 = 1..25 Hz. Its dimmer
            // smooths short pulses. Use its shutter for full-depth strobes.
            if ((i==1 || i==2) && depth==100) {
                frame[a+1]=std::uint8_t(10+std::lround((40./period-1)*245/24));
            } else if (step>=period/2) {
                frame[a]=std::uint8_t((int(frame[a])*(100-depth)+50)/100);
            }
        }
        step=(step+1)%period;
    }
};
