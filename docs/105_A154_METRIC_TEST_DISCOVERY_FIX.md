# A-154 — Paper metric test discovery correction

Static review after A-153 found that the two new test methods had been appended after the unittest main guard and therefore were not discoverable as class methods under pytest/unittest test discovery. The file was rewritten to place both tests inside PaperMetricTests before the main guard.

Status: correction IMPLEMENTED; tests still NOT EXECUTED. Commit: 7004fde491a44300745ddc51e40b74225ee69a82.
