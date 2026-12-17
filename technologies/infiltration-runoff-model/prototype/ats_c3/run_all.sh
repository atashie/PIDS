#!/bin/bash
# registration §6.6: gate pair, then sensitivities; each pair runs base and feature side by side, 4 processes each
cd ~/work
pair() {  # tag max_dt mode nltol
  for f in 0 1; do
    n=$1_$([ $f = 1 ] && echo feat || echo base)
    ATS_NLTOL=$4 python3 make_case.py $n $f $2 $3 > $n.gen.log 2>&1
    ( cd $n; s=$(date +%s); mpiexec -n 4 ats $n.xml > run.log 2>&1; echo "exit=$? wall_s=$(( $(date +%s)-s ))" > done.txt ) &
  done
  wait
  echo "$1 done $(date)"; cat $1_base/done.txt $1_feat/done.txt
}
pair gate 600 uniform 1e-6
pair dt300 300 uniform 1e-6
pair tol7 600 uniform 1e-7
pair graded 600 graded 1e-6
echo ALL DONE
