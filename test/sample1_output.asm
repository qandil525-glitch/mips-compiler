.data
    a: .space 20
    i: .word 0
    x: .word 0
    y: .word 0
.text
.globl main
main:
    li $t0, 3
    sw $t0, x
    lw $t1, x
    li $t2, 2
    add $t3, $t1, $t2
    li $t4, 4
    mul $t5, $t3, $t4
    sw $t5, y
    li $t6, 0
    sw $t6, i
for1:
    lw $t7, i
    li $t8, 5
    slt $t9, $t7, $t8
    beq $t9, $zero, endfor2
    lw $t0, i
    lw $t1, i
    lw $t2, y
    mul $t3, $t1, $t2
    sll $t4, $t0, 2
    la $t5, a
    add $t4, $t4, $t5
    sw $t3, 0($t4)
    lw $t6, i
    li $t7, 1
    add $t8, $t6, $t7
    sw $t8, i
    j for1
endfor2:
    li $t9, 4
    sll $t0, $t9, 2
    la $t1, a
    add $t0, $t0, $t1
    lw $t2, 0($t0)
    move $a0, $t2
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    li $v0, 10
    syscall
