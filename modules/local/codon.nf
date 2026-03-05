process MOD_CODON {
    tag "$file(params.input_tsv).baseName"
    publishDir { params.publish_by_step ? "$params.outdir/codon" : params.outdir }, mode: 'copy', overwrite: true
    conda "$projectDir/envs/base.yml"

    input:
    path INPUT_TSV
    val OUTDIR

    output:
    tuple val('codon'), path('codon.tsv') into OUT

    script:
    """
    python3 \ 
      $projectDir/bin/codon.py \
      --input $INPUT_TSV \
      --output codon.tsv
    """
}
