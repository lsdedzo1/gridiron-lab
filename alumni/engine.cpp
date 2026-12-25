#include <algorithm>
#include <cmath>
#include <cstdint>
using namespace std;
struct RandomStream {
  uint64_t x;
  double u() {
    x ^= x << 13;
    x ^= x >> 7;
    x ^= x << 17;
    return (x >> 11) * 0x1p-53;
  }
};
// A turnover ends the scrimmage play. Never also apply a turnover on downs.
inline void resolveScrimmage(bool &change, int &fieldPosition, int gain,
                             int &yardsToGo, int &down, int &nextStart,
                             int &clock, int (&score)[2], int side) {
  if (change)
    return;
  fieldPosition += gain;
  yardsToGo -= gain;
  if (fieldPosition >= 100) {
    score[side] += 7;
    change = true;
    clock = 10;
  } else if (fieldPosition <= 0) {
    score[1 - side] += 2;
    change = true;
    nextStart = 37;
  } else if (yardsToGo <= 0) {
    down = 1;
    yardsToGo = min(10, 100 - fieldPosition);
  } else if (++down > 4) {
    change = true;
    nextStart = 100 - fieldPosition;
    clock = 11;
  }
}

extern "C" void games(int n, double *in, double *out, uint64_t seed) {
  RandomStream r{seed + 991};
  for (int i = 0; i < 20; i++)
    r.u();
  for (int i = 0; i < n; i++) {
    // columns pass/run advantage in points, pass propensity, opponent blitz,
    // kick bonus, protection, 4th threshold
    double *x = in + 14 * i;
    int score[2] = {}, plays = 0, drives = 0, turnovers = 0;
    for (int half = 0; half < 2; half++) {
      int seconds = 1800, side = half, fieldPosition = 30, down = 1,
          yardsToGo = 10, drivePlays = 0;
      drives++;
      while (seconds > 0) {
        auto a = x + 7 * side;
        int margin = score[side] - score[1 - side];
        bool hurry = seconds < 110 && (half == 0 || margin <= 0),
             runClock = half && seconds < 150 && margin > 0;
        bool change = false;
        int nextStart = 30, clock = 11;
        if ((down == 4 && !(yardsToGo <= a[6] && fieldPosition >= 42) &&
             !(half && hurry && margin < 0 &&
               (seconds < 60 || margin <= -4))) ||
            seconds <= 7) {
          if (fieldPosition >= 58 && !(half && seconds <= 7 && margin < -3)) {
            if (r.u() < clamp(.97 - .015 * max(0, 80 - fieldPosition) -
                                  .008 * max(0, 67 - fieldPosition) + a[4],
                              .25, .99))
              score[side] += 3;
            else
              nextStart = max(20, 107 - fieldPosition);
          } else if (seconds <= 7) {
            if (fieldPosition >= 37 && r.u() < .045)
              score[side] += 7;
          } else
            nextStart = max(5, 100 - fieldPosition - 34 - int(17 * r.u()));
          change = true;
        } else {
          plays++;
          drivePlays++;
          bool pass = r.u() < clamp(a[2] + .17 * (down >= 3 && yardsToGo >= 6) -
                                        .24 * (yardsToGo <= 2) + .25 * hurry -
                                        .34 * runClock - .004 * margin,
                                    .12, .94);
          bool blitz = r.u() < a[3];
          double edge = (pass ? a[0] : a[1]) + .09 * max(0, drivePlays - 7);
          int gain = 0;
          bool stop = false;
          if (r.u() < .038) {
            gain = r.u() < .55 ? -5 : 5;
          } else if (r.u() <
                     (pass ? clamp(.029 - .0009 * edge, .012, .05) : .009)) {
            change = true;
            turnovers++;
            nextStart = clamp(100 - fieldPosition + int(r.u() * 12), 2, 98);
            if (r.u() < .079) {
              score[1 - side] += 7;
              nextStart = 30;
              side = 1 - side;
            }
          } else if (pass) {
            bool pressure =
                r.u() < clamp(.27 + .17 * blitz - .04 * a[5], .1, .65);
            if (pressure && r.u() < .216)
              gain = -3 - int(8 * r.u());
            else if (r.u() < clamp(.722 - .19 * pressure + .009 * edge -
                                       .06 * (fieldPosition > 85),
                                   .3, .91)) {
              gain = int(2 - 10.4 * log(1 - r.u())) +
                     int(.15 * edge + blitz * r.u() * 3);
              stop = r.u() < .12;
            } else
              stop = true;
          } else
            gain = int(-1.7 - 6.8 * log(1 - r.u()) + .17 * edge - .35 * blitz);
          clock = stop ? 8 : hurry ? 13 : runClock ? 41 : 37;
          resolveScrimmage(change, fieldPosition, gain, yardsToGo, down,
                           nextStart, clock, score, side);
        }
        if (seconds <= 7)
          clock = 11;
        seconds -= clock;
        if (change) {
          side = 1 - side;
          fieldPosition = nextStart;
          yardsToGo = min(10, 100 - fieldPosition);
          down = 1;
          drivePlays = 0;
          if (seconds > 0)
            drives++;
        }
      }
    }
    double *o = out + 5 * i;
    o[0] = score[0];
    o[1] = score[1];
    o[2] = plays;
    o[3] = drives;
    o[4] = turnovers;
  }
}
