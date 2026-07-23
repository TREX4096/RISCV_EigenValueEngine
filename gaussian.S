.data
 N:  .word   6
 A:  .float  1.0, 0.0, 0.0, 0.0, 0.0, 0.0,
             0.0, 1.0, 0.0, 0.0, 0.0, 0.0,
             0.0, 0.0, 1.0, 0.0, 0.0, 0.0,
             0.0, 0.0, 0.0, 1.0, 0.0, 0.0,
             0.0, 0.0, 0.0, 0.0, 1.0, 0.0,
             0.0, 0.0, 0.0, 0.0, 0.0, 1.0
 X:  .float  1.0, 2.0, 3.0, 4.0, 5.0, 6.0
 Y:  .space  24

f_zero: 
	.float 0.0
f_one: 
	.float 1.0
f_not_one:
	.float -1.0
    
det_result:
    .float 0.0
    
comparison_flag:
    .word 0
sigma_y:
	.float 0.0
# --- Added sigma_y and print strings ---
str_det:
    .string "\nFinal Determinant: "
str_sigma:
    .string "\nFinal Sum of Y: "
str_flag:
    .string "\nComparison Flag (det > sum): "
    
.text
main:
	#Ax=Y
    la a0, A
    la a1, X
    la a2, Y
    lw a3, N
    jal ra, matvec_mul

    #det[A]
    
    la a0,A
    la a1,X  # Note: a1 and a2 are not used by det_comp, but are ok
    la a2, Y
    lw a3, N        # Was: la a3, N
    
    jal ra, det_comp
    
     # --- Store the determinant value ---
    la t0, det_result   # Load address of det_result
    fsw fa0, 0(t0)      # Store the determinant (from fa0) into det_result
    # -----------------------------------
    
    
    #sigmaY
    la a2,Y
    lw a3, N
    
    jal ra, sum_Y
    
     # --- Store the determinant value ---
    la t0, sigma_y   # Load address of det_result
    fsw fa7, 0(t0)      # Store the determinant (from fa0) into det_result
    # -----------------------------------
    
    jal ra, compare_sum_det
    
# --- Print all final stored values ---
    
    # Print "Final Determinant: "
    li a7, 4
    la a0, str_det
    ecall
    
    # Print det_result
    li a7, 2
    la t0, det_result
    flw fa0, 0(t0)
    ecall
    
    # Print "Final Sum of Y: "
    li a7, 4
    la a0, str_sigma
    ecall
    
    # Print sigma_y
    li a7, 2
    la t0, sigma_y
    flw fa0, 0(t0)
    ecall
    
    # Print "Comparison Flag: "
    li a7, 4
    la a0, str_flag
    ecall
    
    # Print comparison_flag
    li a7, 1
    la t0, comparison_flag
    lw a0, 0(t0)
    ecall
    
    
    li a7, 10       # 10 is the ecall code for "exit"
    ecall           # Tell RARS to stop

det_comp:
	addi sp,sp,-12
	sw ra, 0(sp)
	sw s0, 4(sp)
	sw s1, 8(sp)
	
	la t0, f_zero       # Load address of 0.0
    flw ft7, 0(t0)      # Load the value 0.0 into ft7 (for comparison)
	
	li t0,0             # t0 = i = 0
	
	li s1,1             # s1 = det_sign = 1
	mv s0,a3            # s0 = N
outer_i_loop:
	addi a5,s0,-1       # a5 = N - 1
	bge t0,a5,end_det   # if (i >= N - 1), done
	
	#load Pivot A[i][i]
	mul a5,t0,s0
	add a5,a5,t0
	slli a5,a5,2
	add a5,a0,a5
	flw ft0,0(a5)
	
	feq.s a5,ft0,ft7
	bnez a5, bring_non_zero
	
	j modify_rows

bring_non_zero:
    # --- FIX 2: Start k_swap from i + 1, not N + 1 ---
	addi t2, t0, 1      # t2 = k_swap = i + 1 (Was: addi t2, s0, 1)
	
	#load A[k_swap][i]
find_swap_loop:
	beq t2,s0,matrix_singular # if (k_swap == N), no row found
		
	mul a5,t2,s0
	add a5,a5,t0
	slli a5,a5,2
	add a5,a0,a5
	flw ft1, 0(a5)
	
	feq.s a5, ft1,ft7
	
	beqz a5,swap_rows   # if (A[k_swap][i] != 0), go swap
	
	addi t2,t2,1        # else, check next row
	j find_swap_loop
	
swap_rows:
# Found a row to swap (row t0 and row t2).
	li a5,-1
	mul s1,s1,a5        # det_sign *= -1
	li a4,0             # a4 = k = 0
	
swap_k_loop:
	beq a4,s0,end_swap_loop # for (k = 0; k < N; k++)
	
    # Get &A[i][k]
	mul a5,t0,s0
	add a5,a5,a4
	slli a5,a5,2
	add a5,a0,a5
	
    # Get &A[k_swap][k]
	mul a1,t2,s0
	add a1,a1,a4
	slli a1,a1,2
	add a1,a0,a1
	
	# Load values
	flw ft3, 0(a5)      # ft3 = A[i][k]
	flw ft4, 0(a1)      # ft4 = A[k_swap][k]
	
    # --- FIX 4: Swap fsw instructions ---
	fsw ft4, 0(a5)      # A[i][k] = A[k_swap][k] (Was: fsw ft3, 0(a1))
	fsw ft3, 0(a1)      # A[k_swap][k] = A[i][k] (Was: fsw ft4, 0(a5))
	
	addi a4,a4,1
	j swap_k_loop

end_swap_loop:
    # Reload the new pivot A[i][i]
	mul a5, t0, s0      # a5 = i * N
	add a5, a5, t0      # a5 = i*N + i
	slli a5, a5, 2      # a5 = (i*N + i) * 4
	add a5, a0, a5      # a5 = &A[i][i]
	flw ft0, 0(a5)      # ft0 = A[i][i] (new pivot)

modify_rows:
	addi t1,t0,1        # t1 = j = i + 1

inner_j_loop:
	beq t1,s0,end_inner_loop # for (j = i + 1; j < N; j++)
	
    # Load A[j][i]
	mul a5, t1, s0      # a5 = j * N
	add a5, a5, t0      # a5 = j*N + i
	slli a5, a5, 2      # a5 = (j*N + i) * 4
	add a5, a0, a5      # a5 = &A[j][i]
	flw ft1, 0(a5)      # ft1 = A[j][i]
	
	# Calculate factor = A[j][i] / A[i][i]
	fdiv.s ft6, ft1, ft0    # ft6 = factor
	
	# Start elimination from column k = i
	mv a4, t0           # a4 = k = i
	
upper_loop:
	beq a4, s0, end_upper_loop # for (k = i; k < N; k++)

	# Get A[i][k] (pivot row element)
	mul a5, t0, s0      # a5 = i * N
	add a5, a5, a4      # a5 = i*N + k
	slli a5, a5, 2      # a5 = (i*N + k) * 4
	add a5, a0, a5      # a5 = &A[i][k]
	flw ft3, 0(a5)      # ft3 = A[i][k]

	# Get A[j][k] (current row element)
	mul a5, t1, s0      # a5 = j * N
	add a5, a5, a4      # a5 = j*N + k
	slli a5, a5, 2      # a5 = (j*N + k) * 4
	add a5, a0, a5      # a5 = &A[j][k] (address)
	flw ft4, 0(a5)      # ft4 = A[j][k] (value)

	# A[j][k] -= factor * A[i][k]
	fmul.s ft3, ft6, ft3  # ft3 = factor * A[i][k]
	fsub.s ft4, ft4, ft3  # ft4 = A[j][k] - (factor * A[i][k])

	fsw ft4, 0(a5)      # Store result back in &A[j][k]

	addi a4, a4, 1      # k++
	j upper_loop

end_upper_loop:
	addi t1, t1, 1      # j++
	j inner_j_loop

end_inner_loop:
	addi t0, t0, 1      # i++
	j outer_i_loop

matrix_singular:
    # --- FIX 5: Set return register fa0 to 0.0 and jump to epilogue ---
	la a5, f_zero       # Load address of 0.0
    flw fa0, 0(a5)      # Set return value fa0 = 0.0 (Was: flw ft7, ...)
    j end_epilogue      # Jump to the function end

end_det:
    # Matrix is upper triangular, calculate product of diagonal
	la a5,f_one
	flw ft1, 0(a5)      # ft1 = 1.0 (product)
	
	li t1,0             # t1 = i = 0
diag_product_loop:
	beq t1,s0,end_diag_loop # for (i = 0; i < N; i++)
	
	#get A[i][i]
	mul a5,t1,s0
	add a5,a5,t1
	slli a5,a5,2
	add a5,a0,a5
	flw ft4, 0(a5)
	
	fmul.s ft1,ft1,ft4  # product *= A[i][i]
	
	addi t1,t1,1
	j diag_product_loop

end_diag_loop:
    # Now, apply the sign (s1)
	la a5,f_not_one
	flw ft2,0(a5)       # ft2 = -1.0
	
	bgez s1,apply_sign  # if (s1 >= 0) i.e. (s1 == 1), skip
	j final_multiplication
apply_sign:
	la a5,f_one
	flw ft2,0(a5)       # s1 was 1, so set ft2 = 1.0
	
final_multiplication:
	fmul.s fa0,ft1,ft2  # fa0 = product * (float)det_sign

end_epilogue:
	lw ra,0(sp)
	lw s0, 4(sp)
	lw s1, 8(sp)
	addi sp,sp,12
	ret
	
matvec_mul:
    # Function arguments:
    # a0 = base address of A (matrix)
    # a1 = base address of X (vector)
    # a2 = base address of Y (result vector)
    # a3 = N (dimension)

    # Save registers
    addi sp, sp, -28
    sw ra, 0(sp)
    sw s0, 4(sp)   # s0 = N
    sw s1, 8(sp)   # s1 = base A
    sw s2, 12(sp)  # s2 = base X
    sw s3, 16(sp)  # s3 = base Y
    sw s4, 20(sp)  # s4 = i (outer loop counter)
    sw s5, 24(sp)  # s5 = j (inner loop counter)

    # Store arguments in saved registers
    mv s0, a3       # s0 = N
    mv s1, a0       # s1 = base A
    mv s2, a1       # s2 = base X
    mv s3, a2       # s3 = base Y

    li s4, 0        # i = 0

outer_loop_i:
    # Loop condition: for (i = 0; i < N; i++)
    beq s4, s0, end_mult_vec

    la t0, f_zero       # Load address of 0.0
    flw ft3, 0(t0)      # ft3 (sum for Y[i]) = 0.0
    li s5, 0            # j = 0

inner_loop_j:
    # Loop condition: for (j = 0; j < N; j++)
    beq s5, s0, end_inner_loop_j # --- FIX 3: Label typo fixed ---

    # 1. Calculate address of A[i][j]
    # offset = (i * N + j) * 4
    mul t0, s4, s0    # t0 = i * N
    add t0, t0, s5    # t0 = i * N + j
    slli t0, t0, 2    # t0 = (i * N + j) * 4
    add t0, t0, s1    # t0 = address of A[i][j]
    flw ft0, 0(t0)    # ft0 = A[i][j]

    # 2. Calculate address of X[j]
    # offset = j * 4
    slli t1, s5, 2    # t1 = j * 4
    add t1, t1, s2    # t1 = address of X[j]
    flw ft1, 0(t1)    # ft1 = X[j]

    # 3. Perform calculation
    fmul.s ft2, ft0, ft1   # ft2 = A[i][j] * X[j]
    fadd.s ft3, ft3, ft2   # sum += ft2

    # Increment inner loop counter
    addi s5, s5, 1    # j++
    j inner_loop_j

end_inner_loop_j: # --- FIX 3: Label typo fixed ---
    # Inner loop done, ft3 now holds the value for Y[i]

    # 4. Calculate address of Y[i]
    # offset = i * 4
    slli t2, s4, 2    # t2 = i * 4
    add t2, t2, s3    # t2 = address of Y[i]
    
    # 5. Store the result
    fsw ft3, 0(t2)    # Y[i] = sum

    # Increment outer loop counter
    addi s4, s4, 1    # i++
    j outer_loop_i

end_mult_vec:
    # Restore registers
    lw ra, 0(sp)
    lw s0, 4(sp)
    lw s1, 8(sp)
    lw s2, 12(sp)
    lw s3, 16(sp)
    lw s4, 20(sp)
    lw s5, 24(sp)
    addi sp, sp, 28
    
    ret
    
sum_Y:
    addi sp, sp, -12
    sw ra, 0(sp)
    sw s0, 4(sp)
    sw s1, 8(sp)
    
    mv s0, a2           # store Y starting address
    mv s1, a3           # store N
    
    la t0, f_zero       # Load address of 0.0
    flw fa7, 0(t0)      # Load the value 0.0 into fa7 (sum accumulator)
    li t0, 0            # loop counter i = 0
    
start:
    beq t0, s1, end
    slli a4, t0, 2      # offset = i * 4
    add a4, a4, s0      # address = Y + offset
    flw ft6, 0(a4)      # load float from Y[i]
    fadd.s fa7, fa7, ft6  # sum (in fa7) += Y[i]
    addi t0, t0, 1      # i++
    j start
    
end:
    # fa7 now contains the correct sum
    lw ra, 0(sp)
    lw s0, 4(sp)
    lw s1, 8(sp)
    addi sp, sp, 12
    ret
    
    
compare_sum_det:
	la t0, sigma_y
	flw ft0,0(t0)       # ft0 = sigma_y
	
	la t1, det_result
	flw ft1,0(t1)       
	
	
	fgt.s a5,ft1,ft0    # a5 = (det_result > sigma_y) ? 1 : 0
	
	la t0,comparison_flag
	sw a5,0(t0)        
	
	ret     
