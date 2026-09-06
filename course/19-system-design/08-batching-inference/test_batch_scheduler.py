from batch_scheduler import simulate, step_time, workload


def test_all_tokens_generated_by_both() -> None:
    w = workload(50)
    expected = sum(r.output_tokens for r in w)
    assert simulate(w, continuous=False)["tokens"] == expected
    assert simulate(w, continuous=True)["tokens"] == expected


def test_continuous_beats_static() -> None:
    w = workload()
    static, cont = simulate(w, continuous=False), simulate(w, continuous=True)
    assert cont["throughput_tps"] > static["throughput_tps"]
    assert cont["mean_ttft_s"] < static["mean_ttft_s"] / 3
    assert cont["p95_latency_s"] < static["p95_latency_s"]


def test_batch_size_tradeoff() -> None:
    assert step_time(32) > step_time(1)
    w = workload(300, rate=4)
    small, large = simulate(w, max_batch=4), simulate(w, max_batch=64)
    assert large["throughput_tps"] > small["throughput_tps"]
    assert step_time(64) / 64 < step_time(4) / 4  # per-sequence step cost falls with batch size
