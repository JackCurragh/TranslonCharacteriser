include { MOD_CODON as CODON } from '../../modules/local/codon'

workflow WF_CODON {
    take: CH_INPUT, OUTDIR
    main:
        CODON(CH_INPUT, OUTDIR)
    emit:
        CODON.out
}
