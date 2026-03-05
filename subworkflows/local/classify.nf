include { MOD_CLASSIFY as CLASSIFY } from '../../modules/local/classify'

workflow WF_CLASSIFY {
    take: CH_FEATS, CH_INPUT, OUTDIR
    main:
        CLASSIFY(CH_FEATS, CH_INPUT, OUTDIR)
    emit:
        CLASSIFY.out
}
