"""Chunk length (plan §3.4, rev. 3 R3-2): the sump must not overtop within a chunk
(dt q_in,max / d_s <= ratio) and the chunk must resolve the network's response time."""


def chunk_length(q_in_max, d_s, t_response, dt_max, ratio=0.3):
    dt = min(float(dt_max), float(t_response))
    if q_in_max > 0.0:
        dt = min(dt, ratio * d_s / q_in_max)
    return dt
