include { MOD_PLM as PLM } from '../../modules/local/plm'

workflow WF_PLM {
    take: CH_INPUT, OUTDIR
    main:
        PLM(CH_INPUT, OUTDIR)
    emit:
        PLM.out // emits: tuple('plm', file(embeddings))
}
