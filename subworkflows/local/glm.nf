include { MOD_GLM as GLM } from '../../modules/local/glm'

workflow WF_GLM {
    take: CH_INPUT, OUTDIR
    main:
        GLM(CH_INPUT, OUTDIR)
    emit:
        GLM.out // emits: tuple('glm', file(embeddings))
}
