#pragma once
#include <array>
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdint>

// Apply to a transient copy of one Micro frame. No strobe in cached DMX.
struct ManualGate {
    using Clock = std::chrono::steady_clock;
    Clock::time_point expires{};
    bool whiteBank=false;
    // -1 blanks both Superfly light sources. Otherwise lead the white bank
    // by the configured number of 25 ms writer ticks at fast rates.
    int fastLead=1;
    int mask=0, depth=0, period=0, step=0;
    void clear() { mask=0; }
    bool valid(Clock::time_point now) const { return mask && now<expires; }
    void update(int selected, double hz, int amount, Clock::time_point now) {
        if (selected<1 || selected>255 || !std::isfinite(hz) || hz<1 || hz>20 ||
            amount<1 || amount>100) { clear(); return; }
        const int frames=int(std::lround(40./hz));
        if (!valid(now) || mask!=selected) step=0;
        else if (period!=frames) step=std::min(frames-1, (step*frames+period/2)/period);
        mask=selected;
        period=frames;
        depth=amount;
        expires=now+std::chrono::milliseconds(350);
    }
    void apply(std::array<std::uint8_t,512> &frame, Clock::time_point now) {
        if (!valid(now)) { clear(); return; }
        constexpr int masters[]={168,232,264,198,121,101,115,141};
        // The last digit changes response time even in CH5's steady bands.
        // On this unit 9/189 followed the gate. 0/180 and 0/255 missed
        // pulses. Lead by one writer tick to match measured lens transitions.
        const bool darkFx=whiteBank && fastLead<0;
        const int lead=period>=8 ? 1 : std::clamp(fastLead,0,2);
        const int whitePhase=(step+lead)%period;
        bool lit=false;
        for (int i=0;i<8;++i)
            if ((mask & (1<<i)) && frame[masters[i]-1]) lit=true;
        if (darkFx) {
            frame[140]=0; // Keep motor position/speed, blank colored and white LEDs.
            if (frame[144]) frame[144]=9;
        } else if (whiteBank && lit)
            frame[144]=whitePhase<period/2 ? 189 : 9;
        for (int i=0;i<8;++i) {
            // Do not leave a steady colored beam behind the synchronized white bank.
            if (!(mask & (1<<i)) && !(i==7 && whiteBank && lit)) continue;
            const int a=masters[i]-1;
            if (!frame[a]) continue;
            // Keep the entire rig on one clock. The PicoSpot's free-running
            // shutter produced short, out-of-phase flashes. Reopen on every
            // bright edge and mask dimmer lag during the full-depth dark half.
            const bool pico=i==1 || i==2;
            const int phase=pico && period>=8 ? (step+1)%period : step;
            if (phase>=period/2) {
                if ((i==1 || i==2) && depth==100) frame[a+1]=10;
                frame[a]=std::uint8_t((int(frame[a])*(100-depth)+50)/100);
            }
        }
        step=(step+1)%period;
    }
};
