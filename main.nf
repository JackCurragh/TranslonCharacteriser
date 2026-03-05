nextflow.enable.dsl=2

include { BASELINES }        from './modules/local/baselines'
include { PLM }              from './modules/local/plm'
include { GLM }              from './modules/local/glm'
include { KOZAK }            from './modules/local/kozak'
include { CODON }            from './modules/local/codon'
include { FUSE_FEATURES }    from './modules/local/fuse_features'
include { CLUSTER }          from './modules/local/cluster'
include { CLASSIFY }         from './modules/local/classify'
include { GPNSTAR_PREP }     from './modules/local/gpnstar_prep'
include { GPNSTAR }          from './modules/local/gpnstar'

workflow {
    def steps = params.steps.split(/\s*,\s*/).collect{ it.trim().toLowerCase() }.findAll{ it }
    Channel.fromPath(params.input_tsv).set { CH_INPUT }

    // Source features
    CH_BASE_FEATS = Channel.empty()
    CH_PLM_FEATS  = Channel.empty()
    CH_GLM_FEATS  = Channel.empty()
    CH_KOZAK      = Channel.empty()
    CH_CODON      = Channel.empty()
    CH_GPNSTAR    = Channel.empty()

    if (steps.contains('baselines') || steps.isEmpty()) {
        BASELINES(CH_INPUT, params.outdir)
        CH_BASE_FEATS = BASELINES.out
    }
    if (steps.contains('plm')) {
        PLM(CH_INPUT, params.outdir)
        CH_PLM_FEATS = PLM.out
    }
    if (steps.contains('glm')) {
        GLM(CH_INPUT, params.outdir)
        CH_GLM_FEATS = GLM.out
    }
    if (steps.contains('kozak')) {
        KOZAK(CH_INPUT, params.outdir)
        CH_KOZAK = KOZAK.out
    }
    if (steps.contains('codon')) {
        CODON(CH_INPUT, params.outdir)
        CH_CODON = CODON.out
    }
    if (steps.contains('gpnstar')) {
        GPNSTAR(CH_INPUT, params.outdir)
        CH_GPNSTAR = GPNSTAR.out
    }
    if (steps.contains('gpnstar_prep')) {
        GPNSTAR_PREP(CH_INPUT, params.outdir)
        // Emits BED + map for external WGA; not fused
    }

    // Choose base feature source for downstream steps
    def choose = params.features_source.toLowerCase()
    CH_PLM_FEATS
        .mix(CH_GLM_FEATS)
        .mix(CH_BASE_FEATS)
        .collect()
        .map { lst ->
            def byName = [:]
            lst.each { tuple -> if (tuple) { byName[(tuple[0] as String)] = tuple[1] } }
            def chosen
            if (choose == 'plm' && byName['plm']) chosen = ['plm', byName['plm']]
            else if (choose == 'glm' && byName['glm']) chosen = ['glm', byName['glm']]
            else if (choose == 'baselines' && byName['baselines']) chosen = ['baselines', byName['baselines']]
            else {
                if (byName['plm']) chosen = ['plm', byName['plm']]
                else if (byName['glm']) chosen = ['glm', byName['glm']]
                else chosen = ['baselines', byName['baselines']]
            }
            return chosen
        }
        .set { CH_CHOSEN_FEATS }

    // Fuse with optional modules (kozak/codon/gpnstar)
    CH_CHOSEN_FEATS
        .mix(CH_KOZAK)
        .mix(CH_CODON)
        .mix(CH_GPNSTAR)
        .collect()
        .map { lst -> lst.collect{ it[1] } } // extract files only
        .set { CH_FILES_TO_FUSE }

    FUSE_FEATURES(CH_FILES_TO_FUSE, params.outdir)
    CH_FUSED = FUSE_FEATURES.out

    if (steps.contains('cluster')) {
        CLUSTER(CH_FUSED, params.outdir)
    }
    if (steps.contains('classify')) {
        CLASSIFY(CH_FUSED, CH_INPUT, params.outdir)
    }
}
