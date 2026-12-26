module
public import Mathlib.Tactic
@[expose] public section

namespace Audit

-- Lien supplement 1, original rows O31:Q31 and S31:U31.
def nm : ℚ := 13.375833333333334
def ns : ℚ := 6.8623908107079448
def nn : ℕ := 12
def qm : ℚ := 4.0284615384615368
def qs : ℚ := 5.9856570183087152
def qn : ℕ := 13
def eps : ℚ := 0.000000000001

-- Warren & Atcherson, Figures 3 and 5.
def earlyCNC : ℚ := 0.023
def noiseB : ℚ := 46.29
def noiseE : ℚ := 58.74

theorem ratioNoise : 1.94915 < nm / ns ∧ nm / ns < 1.94916 := by decide +kernel

theorem ratioQuiet : 0.67301 < qm / qs ∧ qm / qs < 0.67302 := by decide +kernel

theorem bonferroni (p : ℝ) (lo : (earlyCNC : ℝ) - 0.0005 ≤ p)
    (hi : p ≤ (earlyCNC : ℝ) + 0.001) : 0.05 < min 1 (3*p) ∧ 3*p ≤ 0.072 := by
  norm_num [earlyCNC] at *
  constructor
  · linarith
  · linarith

theorem bars (b e m : ℝ) (hb : (noiseB : ℝ) - 0.005 ≤ b) (he : e ≤ (noiseE : ℝ) + 0.01)
    (hm : (nm : ℝ) - eps ≤ m) : e - b + 0.91 < m := by
  norm_num [noiseB, noiseE, nm, eps] at *
  linarith

theorem pairedIdentity {n : ℕ} (b e : Fin n → ℝ) :
    (∑ i, (e i - b i)) / n = (∑ i, e i) / n - (∑ i, b i) / n := by
  rw [Finset.sum_sub_distrib, sub_div]

-- Squared integer totals in hundredths of a percentage point.
def ss (v : List ℤ) : ℤ := (v.map (· ^ 2)).sum
def centered (v : List ℤ) (m : ℝ) : ℝ := (v.map (fun x => ((x : ℝ) - 100*m)^2)).sum

theorem expansion (v : List ℤ) (m : ℝ) :
    centered v m = (ss v : ℝ) - 200*m*v.sum + 10000*v.length*m^2 := by
  induction v with
  | nil => simp [centered, ss]
  | cons x xs ih =>
    change ((x : ℝ) - 100*m)^2 + centered xs m = _
    rw [ih]
    simp only [ss, List.map_cons, List.sum_cons, List.length_cons, Int.cast_add, Int.cast_pow,
      Nat.cast_add, Nat.cast_one]
    ring

def total (n k : ℕ) (m s : ℝ) := 10000 * (n * m^2 + k * s^2)

theorem necessary (v : List ℤ) (n k : ℕ) (m s : ℝ)
    (hn : v.length = n) (hm : (v.sum : ℝ) = 100*n*m)
    (hs : centered v m = 10000*k*s^2) : (ss v : ℝ) = total n k m s := by
  rw [expansion, hn, hm] at hs
  unfold total
  linarith

theorem increasing (n k : ℕ) {x y u v : ℝ} (hx : 0 ≤ x) (hy : 0 ≤ y)
    (hu : x ≤ u) (hv : y ≤ v) : total n k x y ≤ total n k u v := by
  unfold total
  have a := (sq_le_sq₀ hx (hx.trans hu)).mpr hu
  have b := (sq_le_sq₀ hy (hy.trans hv)).mpr hv
  gcongr

def nearCell (x : ℝ) (r : ℚ) := (r : ℝ) - eps ≤ x ∧ x ≤ (r : ℝ) + eps

theorem exclude (n k : ℕ) (m s : ℚ) (a : ℤ)
    (pm : (0 : ℝ) ≤ (m : ℝ) - eps) (ps : (0 : ℝ) ≤ (s : ℝ) - eps)
    (lo : (a : ℝ) < total n k ((m : ℝ) - eps) ((s : ℝ) - eps))
    (hi : total n k ((m : ℝ) + eps) ((s : ℝ) + eps) < (a : ℝ) + 1)
    (x y : ℝ) (mx : nearCell x m) (sy : nearCell y s) (z : ℤ) :
    (z : ℝ) ≠ total n k x y := by
  intro h
  have l : (a : ℝ) < z := by
    rw [h]
    exact lo.trans_le (increasing n k pm ps mx.1 sy.1)
  have u : (z : ℝ) < (a : ℝ) + 1 := by
    rw [h]
    exact lt_of_le_of_lt (increasing n k (pm.trans mx.1) (ps.trans sy.1) mx.2 sy.2) hi
  have z1 : a < z := by exact_mod_cast l
  have z2 : z < a + 1 := by exact_mod_cast u
  omega

theorem noSampleNoise (m s : ℝ) (hm : nearCell m nm) (hs : nearCell s ns) (z : ℤ) :
    (z : ℝ) ≠ total nn (nn - 1) m s := by
  apply exclude nn (nn - 1) nm ns 26649714 _ _ _ _ m s hm hs z <;>
    norm_num [total, nn, nm, ns, eps]

theorem noSampleQuiet (m s : ℝ) (hm : nearCell m qm) (hs : nearCell s qs) (z : ℤ) :
    (z : ℝ) ≠ total qn (qn - 1) m s := by
  apply exclude qn (qn - 1) qm qs 6409076 _ _ _ _ m s hm hs z <;>
    norm_num [total, qn, qm, qs, eps]

-- Sorted late-panel changes and one synthetic witness per outcome.
def noise : List ℤ := [-139,545,745,954,1246,1254,1455,1599,1870,1930,2054,2363]
def quiet : List ℤ := [-992,-468,28,81,275,540,593,596,688,691,809,899,1405]
def nw : List ℤ := [-142,561,762,970,1263,1271,1470,1616,1887,1947,2071,2375]
def qw : List ℤ := [-991,-461,35,89,281,548,601,604,696,698,817,907,1413]

def close (k : ℤ) : List ℤ → List ℤ → Bool
  | [], [] => true
  | x :: xs, y :: ys => decide (|x-y| ≤ k) && close k xs ys
  | _, _ => false

theorem witnessNoise : nw.length = nn ∧ nw.sum = 16051 ∧ ss nw = 27120639 ∧
    close 17 noise nw = true := by decide +kernel

theorem witnessQuiet : qw.length = qn ∧ qw.sum = 5237 ∧ ss qw = 6767357 ∧
    close 8 quiet qw = true := by decide +kernel

noncomputable def gridMean (v : List ℤ) : ℝ := (v.sum : ℝ) / (100*v.length)
noncomputable def gridVar (v : List ℤ) : ℝ := centered v (gridMean v) / (10000*v.length)

theorem witnessIntervalsNoise :
    nearCell (gridMean nw) nm ∧ nearCell (Real.sqrt (gridVar nw)) ns := by
  obtain ⟨hl, hs, hq, -⟩ := witnessNoise
  unfold nearCell gridVar
  rw [expansion]
  simp only [gridMean, hl, hs, hq, nm, ns, nn, eps]
  refine ⟨⟨?_,?_⟩,?_,?_⟩
  · norm_num
  · norm_num
  · apply Real.le_sqrt_of_sq_le
    norm_num
  · apply Real.sqrt_le_iff.mpr
    norm_num

theorem witnessIntervalsQuiet :
    nearCell (gridMean qw) qm ∧ nearCell (Real.sqrt (gridVar qw)) qs := by
  obtain ⟨hl, hs, hq, -⟩ := witnessQuiet
  unfold nearCell gridVar
  rw [expansion]
  simp only [gridMean, hl, hs, hq, qm, qs, qn, eps]
  refine ⟨⟨?_,?_⟩,?_,?_⟩
  · norm_num
  · norm_num
  · apply Real.le_sqrt_of_sq_le
    norm_num
  · apply Real.sqrt_le_iff.mpr
    norm_num

def raised (k : ℤ) (a : List ℤ) := a.map (· + k)

theorem cap (k m : ℤ) (a v : List ℤ) (h : close k a v = true)
    (floorBound : ∀ x ∈ a, m ≤ x + k) :
    0 ≤ (raised k a).sum - v.sum ∧ ss v ≤ ss (raised k a) -
      2*m*((raised k a).sum-v.sum) + ((raised k a).sum-v.sum)^2 := by
  induction a generalizing v with
  | nil =>
    cases v <;> simp_all [close, raised, ss]
  | cons x xs ih =>
    cases v with
    | nil => simp [close] at h
    | cons y ys =>
      simp only [close, Bool.and_eq_true, decide_eq_true_eq, abs_le] at h
      simp only [List.forall_mem_cons] at floorBound
      obtain ⟨hp, hq⟩ := ih ys h.2 floorBound.2
      have hu : 0 ≤ x+k-y := by omega
      have hv := mul_nonneg (sub_nonneg.mpr floorBound.1) hu
      have hw := mul_nonneg hu hp
      have e1 : (raised k (x :: xs)).sum = x+k + (raised k xs).sum := rfl
      have e2 : ss (raised k (x :: xs)) = (x+k)^2 + ss (raised k xs) := rfl
      have e3 : ss (y :: ys) = y^2 + ss ys := rfl
      rw [e1, List.sum_cons, e2, e3]
      constructor <;> linarith

theorem noiseLower (v : List ℤ) (s : v.sum = 16051) (q : ss v = 27120639) :
    close 16 noise v ≠ true := by
  intro h
  have r := (cap 16 (-123) noise v h (by decide +kernel)).2
  have a : (raised 16 noise).sum = 16068 := by decide +kernel
  have b : ss (raised 16 noise) = 27115934 := by decide +kernel
  rw [a,b,s,q] at r
  norm_num at r

theorem quietLower (v : List ℤ) (s : v.sum = 5237) :
    close 7 quiet v ≠ true := by
  intro h
  have r := (cap 7 (-1000) quiet v h (by decide +kernel)).1
  have a : (raised 7 quiet).sum = 5236 := by decide +kernel
  rw [a,s] at r
  norm_num at r

theorem uniqueTotal (a z : ℤ) (lo : (a : ℝ) - 1 < z) (hi : (z : ℝ) < a + 1) : z = a := by
  have h₁ : a - 1 < z := by exact_mod_cast lo
  have h₂ : z < a + 1 := by exact_mod_cast hi
  omega

theorem noiseMinRadius (v : List ℤ) (m s : ℝ) (hn : v.length = nn)
    (mCell : nearCell m nm) (sCell : nearCell s ns)
    (hm : (v.sum : ℝ) = 100*nn*m) (hs : centered v m = 10000*nn*s^2) :
    close 16 noise v ≠ true := by
  have h := necessary v nn nn m s hn hm hs
  have a : (0 : ℝ) ≤ (nm : ℝ) - eps := by norm_num [nm, eps]
  have b : (0 : ℝ) ≤ (ns : ℝ) - eps := by norm_num [ns, eps]
  have l := increasing nn nn a b mCell.1 sCell.1
  have u := increasing nn nn (a.trans mCell.1) (b.trans sCell.1) mCell.2 sCell.2
  apply noiseLower
  · apply uniqueTotal <;> rw [hm] <;> norm_num [nearCell, nm, eps, nn] at * <;> linarith
  · apply uniqueTotal <;> rw [h]
    · apply lt_of_lt_of_le _ l
      norm_num [total, nn, nm, ns, eps]
    · apply lt_of_le_of_lt u
      norm_num [total, nn, nm, ns, eps]

theorem quietMinRadius (v : List ℤ) (m : ℝ) (mCell : nearCell m qm)
    (hm : (v.sum : ℝ) = 100*qn*m) : close 7 quiet v ≠ true := by
  apply quietLower
  apply uniqueTotal <;> rw [hm] <;> norm_num [nearCell, qm, eps, qn] at * <;> linarith

theorem noiseSampleImpossible (v : List ℤ) (m s : ℝ) (hn : v.length = nn)
    (mCell : nearCell m nm) (sCell : nearCell s ns) (hm : (v.sum : ℝ) = 100*nn*m) :
    centered v m ≠ 10000*((nn-1 : ℕ) : ℝ)*s^2 := by
  intro hs
  exact noSampleNoise m s mCell sCell (ss v) (necessary v nn (nn-1) m s hn hm hs)

theorem quietSampleImpossible (v : List ℤ) (m s : ℝ) (hn : v.length = qn)
    (mCell : nearCell m qm) (sCell : nearCell s qs) (hm : (v.sum : ℝ) = 100*qn*m) :
    centered v m ≠ 10000*((qn-1 : ℕ) : ℝ)*s^2 := by
  intro hs
  exact noSampleQuiet m s mCell sCell (ss v) (necessary v qn (qn-1) m s hn hm hs)

end Audit
