process MOD_CLUSTER {
    tag "$file(params.input_tsv).baseName"
    publishDir { params.publish_by_step ? "$params.outdir/cluster" : params.outdir }, mode: 'copy', overwrite: true
    conda "$projectDir/envs/base.yml"

    input:
    tuple val(SRC), path(FEATS)
    val OUTDIR

    output:
    path 'clusters.tsv' into OUT

    script:
    """
    python3 \ 
      $projectDir/bin/cluster.py \
      --features $FEATS \
      --output clusters.tsv
    """
}
